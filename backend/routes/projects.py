from fastapi import APIRouter, HTTPException
from database import get_supabase
from schemas.schemas import ProjectCreate

router = APIRouter(prefix="/api/projects", tags=["projects"])


@router.get("/{profile_id}")
def get_projects(profile_id: str):
    sb = get_supabase()
    result = sb.table("projects").select("*").eq("profile_id", profile_id).order("display_order").execute()
    return {"projects": result.data}


@router.post("/{profile_id}")
def create_project(profile_id: str, data: ProjectCreate):
    sb = get_supabase()
    result = sb.table("projects").insert({**data.model_dump(), "profile_id": profile_id}).execute()
    if not result.data:
        raise HTTPException(status_code=500, detail="Failed to create project")
    return {"project": result.data[0], "message": "Project created"}


@router.put("/{project_id}")
def update_project(project_id: str, data: ProjectCreate):
    sb = get_supabase()
    result = sb.table("projects").update(data.model_dump()).eq("id", project_id).execute()
    if not result.data:
        raise HTTPException(status_code=404, detail="Project not found")
    return {"project": result.data[0], "message": "Project updated"}


@router.delete("/{project_id}")
def delete_project(project_id: str):
    sb = get_supabase()
    result = sb.table("projects").delete().eq("id", project_id).execute()
    return {"message": "Project deleted"}
