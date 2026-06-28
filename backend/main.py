from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import Base, engine
from api.profile import router as profile_router
from api.jobs import router as jobs_router
from api.applications import router as applications_router

# Create all tables on startup
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="AI Job Auto Apply",
    description="Automatically generate and submit tailored job applications using AI.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Next.js dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(profile_router)
app.include_router(jobs_router)
app.include_router(applications_router)


@app.get("/health")
def health():
    return {"status": "ok"}
