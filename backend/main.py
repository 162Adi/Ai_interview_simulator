from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routers import interview, vision

app = FastAPI(title="AI Interview Evaluation System", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(interview.router, prefix="/api/interview", tags=["interview"])
app.include_router(vision.router, prefix="/api/vision", tags=["vision"])

@app.get("/")
def read_root():
    return {"message": "AI Interview Evaluation System Running"}
