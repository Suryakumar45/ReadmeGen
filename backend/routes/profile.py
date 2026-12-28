from fastapi import APIRouter, HTTPException
from database import get_supabase
from schemas.schemas import (
    ProfileCreate, ProfileResponse,
    AboutCreate, AboutResponse,
    SocialLinksCreate, SocialLinksResponse,
    GitHubSettingsCreate, GitHubSettingsResponse,
)

router = APIRouter(prefix="/api/profile", tags=["profile"])


@router.post("", response_model=dict)
def create_profile(data: ProfileCreate):
    sb = get_supabase()
    result = sb.table("profiles").insert(data.model_dump()).execute()
    if not result.data:
        raise HTTPException(status_code=500, detail="Failed to create profile")
    profile = result.data[0]
    profile_id = profile["id"]
    sb.table("about_data").insert({"profile_id": profile_id}).execute()
    sb.table("social_links").insert({"profile_id": profile_id}).execute()
    sb.table("github_settings").insert({"profile_id": profile_id}).execute()
    return {"profile": profile, "message": "Profile created"}


@router.get("/{profile_id}")
def get_profile(profile_id: str):
    sb = get_supabase()
    profile = sb.table("profiles").select("*").eq("id", profile_id).single().execute()
    if not profile.data:
        raise HTTPException(status_code=404, detail="Profile not found")
    about = sb.table("about_data").select("*").eq("profile_id", profile_id).execute()
    social = sb.table("social_links").select("*").eq("profile_id", profile_id).execute()
    github = sb.table("github_settings").select("*").eq("profile_id", profile_id).execute()
    tech = sb.table("tech_stacks").select("*").eq("profile_id", profile_id).execute()
    projects = sb.table("projects").select("*").eq("profile_id", profile_id).execute()
    education = sb.table("education").select("*").eq("profile_id", profile_id).execute()
    experience = sb.table("experience").select("*").eq("profile_id", profile_id).execute()
    achievements = sb.table("achievements").select("*").eq("profile_id", profile_id).execute()
    return {
        "profile": profile.data,
        "about": about.data[0] if about.data else None,
        "social_links": social.data[0] if social.data else None,
        "github_settings": github.data[0] if github.data else None,
        "tech_stacks": tech.data,
        "projects": projects.data,
        "education": education.data,
        "experience": experience.data,
        "achievements": achievements.data,
    }


@router.put("/{profile_id}")
def update_profile(profile_id: str, data: ProfileCreate):
    sb = get_supabase()
    result = sb.table("profiles").update(data.model_dump()).eq("id", profile_id).execute()
    if not result.data:
        raise HTTPException(status_code=404, detail="Profile not found")
    return {"profile": result.data[0], "message": "Profile updated"}


@router.put("/{profile_id}/about")
def update_about(profile_id: str, data: AboutCreate):
    sb = get_supabase()
    result = sb.table("about_data").update(data.model_dump()).eq("profile_id", profile_id).execute()
    if not result.data:
        sb.table("about_data").insert({**data.model_dump(), "profile_id": profile_id}).execute()
        return {"message": "About created"}
    return {"about": result.data[0], "message": "About updated"}


@router.put("/{profile_id}/social")
def update_social(profile_id: str, data: SocialLinksCreate):
    sb = get_supabase()
    result = sb.table("social_links").update(data.model_dump()).eq("profile_id", profile_id).execute()
    if not result.data:
        sb.table("social_links").insert({**data.model_dump(), "profile_id": profile_id}).execute()
        return {"message": "Social links created"}
    return {"social_links": result.data[0], "message": "Social links updated"}


@router.put("/{profile_id}/github-settings")
def update_github_settings(profile_id: str, data: GitHubSettingsCreate):
    sb = get_supabase()
    result = sb.table("github_settings").update(data.model_dump()).eq("profile_id", profile_id).execute()
    if not result.data:
        sb.table("github_settings").insert({**data.model_dump(), "profile_id": profile_id}).execute()
        return {"message": "GitHub settings created"}
    return {"github_settings": result.data[0], "message": "GitHub settings updated"}
