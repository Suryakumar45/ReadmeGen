from fastapi import APIRouter, HTTPException
from database import get_supabase
from schemas.schemas import ExperienceCreate

router = APIRouter(prefix="/api/experience", tags=["experience"])


@router.get("/{profile_id}")
def get_experience(profile_id: str):
    sb = get_supabase()
    result = sb.table("experience").select("*").eq("profile_id", profile_id).order("display_order").execute()
    return {"experience": result.data}


@router.post("/{profile_id}")
def create_experience(profile_id: str, data: ExperienceCreate):
    sb = get_supabase()
    result = sb.table("experience").insert({**data.model_dump(), "profile_id": profile_id}).execute()
    if not result.data:
        raise HTTPException(status_code=500, detail="Failed to create experience entry")
    return {"experience": result.data[0], "message": "Experience created"}


@router.put("/{experience_id}")
def update_experience(experience_id: str, data: ExperienceCreate):
    sb = get_supabase()
    result = sb.table("experience").update(data.model_dump()).eq("id", experience_id).execute()
    if not result.data:
        raise HTTPException(status_code=404, detail="Experience entry not found")
    return {"experience": result.data[0], "message": "Experience updated"}


@router.delete("/{experience_id}")
def delete_experience(experience_id: str):
    sb = get_supabase()
    result = sb.table("experience").delete().eq("id", experience_id).execute()
    return {"message": "Experience deleted"}
