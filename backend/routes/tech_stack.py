from fastapi import APIRouter, HTTPException
from database import get_supabase
from schemas.schemas import TechStackCreate

router = APIRouter(prefix="/api/tech-stack", tags=["tech_stack"])


@router.get("/{profile_id}")
def get_tech_stack(profile_id: str):
    sb = get_supabase()
    result = sb.table("tech_stacks").select("*").eq("profile_id", profile_id).execute()
    return {"tech_stacks": result.data}


@router.post("/{profile_id}")
def add_tech(profile_id: str, data: TechStackCreate):
    sb = get_supabase()
    existing = sb.table("tech_stacks").select("*").eq("profile_id", profile_id).eq("technology", data.technology).execute()
    if existing.data:
        raise HTTPException(status_code=400, detail="Technology already exists")
    result = sb.table("tech_stacks").insert({**data.model_dump(), "profile_id": profile_id}).execute()
    if not result.data:
        raise HTTPException(status_code=500, detail="Failed to add technology")
    return {"tech_stack": result.data[0], "message": "Technology added"}


@router.delete("/{tech_id}")
def remove_tech(tech_id: str):
    sb = get_supabase()
    result = sb.table("tech_stacks").delete().eq("id", tech_id).execute()
    return {"message": "Technology removed"}
