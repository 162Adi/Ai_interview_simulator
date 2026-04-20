from fastapi import APIRouter, WebSocket, WebSocketDisconnect
import cv2
import numpy as np
import base64
import json

router = APIRouter()

try:
    from ultralytics import YOLO
    print("Loading YOLOv8 model for vision...")
    yolo_model = YOLO("yolov8n.pt")
except Exception as e:
    print(f"YOLO load error: {e}")
    yolo_model = None

try:
    import mediapipe.python.solutions.face_mesh as mp_face_mesh
    face_mesh = mp_face_mesh.FaceMesh(
        max_num_faces=1,
        refine_landmarks=True,
        min_detection_confidence=0.5,
        min_tracking_confidence=0.5
    )
except Exception as e:
    print(f"Mediapipe load error: {e}")
    face_mesh = None

def detect_objects(frame):
    # Detect persons and cell phones
    person_count = 0
    phone_detected = False
    
    if yolo_model:
        results = yolo_model(frame, verbose=False)
        for box in results[0].boxes:
            class_id = int(box.cls[0])
            name = yolo_model.names[class_id]
            if name == "person":
                person_count += 1
            if name == "cell phone":
                phone_detected = True
    else:
        # Dummy values
        person_count = 1
        
    return person_count, phone_detected

def analyze_eye_tracking(frame):
    # Very basic head-pose/eye tracking proxy using MediaPipe
    looking_at_screen = True
    if face_mesh:
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = face_mesh.process(rgb_frame)
        if results.multi_face_landmarks:
            # We would normally compute the iris position relative to the eye bounding box
            # For this MVP, we assume if face landmarks are visible, they are facing the screen.
            looking_at_screen = True
        else:
            looking_at_screen = False
            
    return looking_at_screen

@router.websocket("/ws/vision")
async def vision_websocket(websocket: WebSocket):
    await websocket.accept()
    violation_frames = 0
    strike_count = 0
    look_away_frames = 0
    cumulative_behavior_score = 100
    
    try:
        while True:
            data = await websocket.receive_text()
            # Expecting base64 image chunk
            if data.startswith("data:image"):
                header, encoded = data.split(",", 1)
                img_data = base64.b64decode(encoded)
                np_arr = np.frombuffer(img_data, np.uint8)
                frame = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
                
                if frame is not None:
                    # 1. Cheating Detection via YOLO
                    persons, phone = detect_objects(frame)
                    
                    # 2. Eye tracking via MediaPipe
                    eye_contact = analyze_eye_tracking(frame)
                    
                    # 3. Behavior Score Reduction
                    flags = []
                    
                    if persons > 1:
                        cumulative_behavior_score -= 5
                        flags.append("Multiple persons detected!")
                    elif persons == 0:
                        cumulative_behavior_score -= 1
                        flags.append("No person detected.")
                        
                    if phone:
                        cumulative_behavior_score -= 10
                        flags.append("Cell phone detected! Potential cheating.")
                        
                    # State Machine: Frame Violations -> Strikes
                    if persons > 1 or phone:
                        violation_frames += 1
                        if violation_frames > 10:  # ~1 second of sustained cheating registers a formal strike
                            strike_count += 1
                            violation_frames = 0
                    
                    if not eye_contact:
                        look_away_frames += 1
                        if look_away_frames > 20: 
                            flags.append("WARNING: Looking away from screen detected.")
                            cumulative_behavior_score -= 2
                    else:
                        look_away_frames = max(0, look_away_frames - 1)
                        
                    # Enforce Strict Striking Rule
                    if strike_count == 1:
                        flags.append("CRITICAL WARNING: Integrity Violation Detected. One more violation will terminate the interview.")
                    elif strike_count >= 2:
                        await websocket.send_json({
                            "terminate": True, 
                            "reason": "Interview Terminated: Multiple integrity violations detected (Multiface / Phone usage)."
                        })
                        continue
                        
                    response = {
                        "behavior_score": cumulative_behavior_score,
                        "flags": flags,
                        "person_count": persons,
                        "phone_detected": phone
                    }
                    
                    await websocket.send_json(response)
                else:
                    await websocket.send_json({"error": "Invalid frame"})
                    
    except WebSocketDisconnect:
        print("Vision client disconnected")
    except Exception as e:
        print(f"WS error: {e}")
        try:
            await websocket.send_json({"error": str(e)})
        except:
            pass
