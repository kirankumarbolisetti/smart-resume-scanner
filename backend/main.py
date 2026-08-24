import os
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from .config import UPLOAD_DIR
from .database import init_db
from .routes import resumes, jobs, evaluation, export, seed

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("smart-resume-screener")


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize SQLite database schema on startup
    logger.info("Initializing database schema...")
    init_db()
    logger.info("Smart Resume Screener Backend API ready.")
    yield
    logger.info("Shutting down Smart Resume Screener Backend...")


app = FastAPI(
    title="Smart Resume Screener API",
    description="AI-powered Resume Parser, Skill Extractor, and Semantic Job Description Matching Engine",
    version="1.0.0",
    lifespan=lifespan
)

# Enable CORS for frontend dashboard development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API Routers
app.include_router(resumes.router)
app.include_router(jobs.router)
app.include_router(evaluation.router)
app.include_router(export.router)
app.include_router(seed.router)


@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "service": "Smart Resume Screener API",
        "version": "1.0.0"
    }


# Mount built frontend static files if present (Unified Full-Stack Deployment)
from pathlib import Path
from fastapi.responses import FileResponse

FRONTEND_DIST = Path(__file__).resolve().parent.parent / "frontend" / "dist"
if FRONTEND_DIST.exists():
    app.mount("/assets", StaticFiles(directory=FRONTEND_DIST / "assets"), name="assets")

    @app.get("/{full_path:path}")
    async def serve_spa(full_path: str):
        file_candidate = FRONTEND_DIST / full_path
        if file_candidate.is_file():
            return FileResponse(file_candidate)
        return FileResponse(FRONTEND_DIST / "index.html")


if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run("backend.main:app", host="0.0.0.0", port=port, reload=False)
