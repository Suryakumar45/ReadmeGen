from fastapi import APIRouter, HTTPException
from database import get_supabase
from schemas.schemas import AchievementCreate

router = APIRouter(prefix="/api/achievements", tags=["achievements"])


@router.get("/{profile_id}")
def get_achievements(profile_id: str):
    sb = get_supabase()
    result = sb.table("achievements").select("*").eq("profile_id", profile_id).order("display_order").execute()
    return {"achievements": result.data}


@router.post("/{profile_id}")
def create_achievement(profile_id: str, data: AchievementCreate):
    sb = get_supabase()
    result = sb.table("achievements").insert({**data.model_dump(), "profile_id": profile_id}).execute()
    if not result.data:
        raise HTTPException(status_code=500, detail="Failed to create achievement")
    return {"achievement": result.data[0], "message": "Achievement created"}


@router.put("/{achievement_id}")
def update_achievement(achievement_id: str, data: AchievementCreate):
    sb = get_supabase()
    result = sb.table("achievements").update(data.model_dump()).eq("id", achievement_id).execute()
    if not result.data:
        raise HTTPException(status_code=404, detail="Achievement not found")
    return {"achievement": result.data[0], "message": "Achievement updated"}


@router.delete("/{achievement_id}")
def delete_achievement(achievement_id: str):
    sb = get_supabase()
    result = sb.table("achievements").delete().eq("id", achievement_id).execute()
    return {"message": "Achievement deleted"}
