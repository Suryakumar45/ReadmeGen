from fastapi import APIRouter
from schemas.schemas import ReadmeGenerateRequest, ReadmeGenerateResponse
from services.readme_generator import generate_readme

router = APIRouter(prefix="/api/readme", tags=["readme"])


@router.post("/generate", response_model=ReadmeGenerateResponse)
def generate(data: ReadmeGenerateRequest):
    markdown = generate_readme(data)
    return ReadmeGenerateResponse(markdown=markdown)
