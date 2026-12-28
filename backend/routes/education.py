from fastapi import APIRouter, HTTPException
from database import get_supabase
from schemas.schemas import EducationCreate

router = APIRouter(prefix="/api/education", tags=["education"])


@router.get("/{profile_id}")
def get_education(profile_id: str):
    sb = get_supabase()
    result = sb.table("education").select("*").eq("profile_id", profile_id).order("display_order").execute()
    return {"education": result.data}


@router.post("/{profile_id}")
def create_education(profile_id: str, data: EducationCreate):
    sb = get_supabase()
    result = sb.table("education").insert({**data.model_dump(), "profile_id": profile_id}).execute()
    if not result.data:
        raise HTTPException(status_code=500, detail="Failed to create education entry")
    return {"education": result.data[0], "message": "Education created"}


@router.put("/{education_id}")
def update_education(education_id: str, data: EducationCreate):
    sb = get_supabase()
    result = sb.table("education").update(data.model_dump()).eq("id", education_id).execute()
    if not result.data:
        raise HTTPException(status_code=404, detail="Education entry not found")
    return {"education": result.data[0], "message": "Education updated"}


@router.delete("/{education_id}")
def delete_education(education_id: str):
    sb = get_supabase()
    result = sb.table("education").delete().eq("id", education_id).execute()
    return {"message": "Education deleted"}
