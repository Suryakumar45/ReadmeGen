from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from config import settings
from routes import (
    profile_router, projects_router, education_router,
    experience_router, achievements_router, tech_stack_router,
    readme_router,
)

app = FastAPI(
    title="README Generator API",
    description="Backend API for GitHub Profile README Generator",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL, "http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(profile_router)
app.include_router(projects_router)
app.include_router(education_router)
app.include_router(experience_router)
app.include_router(achievements_router)
app.include_router(tech_stack_router)
app.include_router(readme_router)


@app.get("/api/health")
def health_check():
    return {"status": "ok"}


FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"


# Pretty URL for the builder. Declared before the catch-all StaticFiles mount
# so it wins the match, and it serves the very same builder.html that
# /builder.html serves, so refresh and direct links both land on the builder
# without a redirect changing the URL.
@app.get("/builder", include_in_schema=False)
def builder_page():
    return FileResponse(FRONTEND_DIR / "builder.html")


# FRONTEND_DIR is absolute so the app serves its frontend no matter which
# directory the process was started from. A relative "../frontend" silently
# breaks under hosts that launch the app from the repo root.
app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")
