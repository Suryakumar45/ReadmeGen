from pydantic import BaseModel, Field
from typing import Optional, List, Dict
from uuid import UUID


class ProfileCreate(BaseModel):
    github_username: str = ""
    name: str = ""
    title: str = ""
    location: str = ""
    current_work: str = ""
    portfolio: str = ""


class ProfileResponse(ProfileCreate):
    id: UUID
    created_at: Optional[str] = None
    updated_at: Optional[str] = None


class AboutCreate(BaseModel):
    bio: str = ""
    currently_learning: str = ""
    currently_working_on: str = ""
    looking_for: str = ""
    interests: str = ""


class AboutResponse(AboutCreate):
    id: UUID
    profile_id: UUID
    created_at: Optional[str] = None
    updated_at: Optional[str] = None


class SocialLinksCreate(BaseModel):
    github: str = ""
    linkedin: str = ""
    instagram: str = ""
    twitter: str = ""
    portfolio: str = ""
    email: str = ""
    youtube: str = ""
    discord: str = ""
    leetcode: str = ""


class SocialLinksResponse(SocialLinksCreate):
    id: UUID
    profile_id: UUID
    created_at: Optional[str] = None
    updated_at: Optional[str] = None


class TechStackCreate(BaseModel):
    category: str
    technology: str


class TechStackResponse(TechStackCreate):
    id: UUID
    profile_id: UUID
    created_at: Optional[str] = None


class GitHubSettingsCreate(BaseModel):
    show_stats: bool = True
    show_top_languages: bool = True
    show_streak: bool = True
    show_trophies: bool = False
    show_profile_views: bool = False
    show_contribution_graph: bool = False


class GitHubSettingsResponse(GitHubSettingsCreate):
    id: UUID
    profile_id: UUID
    created_at: Optional[str] = None
    updated_at: Optional[str] = None


class ProjectCreate(BaseModel):
    name: str = ""
    description: str = ""
    technologies: str = ""
    github_url: str = ""
    live_url: str = ""
    display_order: int = 0


class ProjectResponse(ProjectCreate):
    id: UUID
    profile_id: UUID
    created_at: Optional[str] = None
    updated_at: Optional[str] = None


class EducationCreate(BaseModel):
    institution: str = ""
    degree: str = ""
    field: str = ""
    year: str = ""
    description: str = ""
    display_order: int = 0


class EducationResponse(EducationCreate):
    id: UUID
    profile_id: UUID
    created_at: Optional[str] = None
    updated_at: Optional[str] = None


class ExperienceCreate(BaseModel):
    company: str = ""
    role: str = ""
    duration: str = ""
    description: str = ""
    technologies: str = ""
    display_order: int = 0


class ExperienceResponse(ExperienceCreate):
    id: UUID
    profile_id: UUID
    created_at: Optional[str] = None
    updated_at: Optional[str] = None


class AchievementCreate(BaseModel):
    title: str = ""
    description: str = ""
    link: str = ""
    display_order: int = 0


class AchievementResponse(AchievementCreate):
    id: UUID
    profile_id: UUID
    created_at: Optional[str] = None
    updated_at: Optional[str] = None


class ReadmeLayoutItem(BaseModel):
    """One section placed in a layout row: its id and its width share
    of the row (auto | full | half | third)."""

    id: str = ""
    width: str = "full"


class ReadmeLayoutSpec(BaseModel):
    """Drag-and-drop README arrangement - the only customization the
    generator honours. Mirrors frontend/js/readme-layout.js: no
    colours, no fonts, no card styling, just section order, the
    row/column structure and the alignment. Optional: when omitted the
    generator uses its default arrangement."""

    alignment: str = "centered"  # centered | left
    preset: str = ""             # single | two | stats | portfolio | custom | ""
    rows: Optional[List[List[ReadmeLayoutItem]]] = None


class WidgetThemeSpec(BaseModel):
    """Theme configuration for a single GitHub-section widget.

    Mirrors frontend/js/widget-themes.js: every widget carries the same
    core controls (theme preset, background/border toggles, five colour
    slots plus per-slot overrides) and a few component-specific fields.
    Unknown keys and out-of-range values are dropped during
    normalisation rather than rejected, exactly like the JavaScript.
    """

    theme: str = "inherit"
    background: bool = True
    border: bool = True
    colors: Dict[str, str] = {}
    custom_colors: Dict[str, str] = {}
    # stats
    lifetime_commits: bool = False
    private_commits: bool = False
    stats: Dict[str, bool] = {}
    # languages / streak / trophies / visitors / extra
    layout: str = ""
    icon: str = "default"
    color: str = "theme"
    style: str = "flat"


class HeroBannerCreate(BaseModel):
    """Animated GIF pinned above every other section of the README.

    The frontend only ever fills this from its curated pool - there is no
    URL input anywhere - so `url` is either a repo-relative asset path
    (assets/banners/<category>/<name>.gif) or a canonical, query-free
    https .gif. The generator re-checks that shape anyway.
    """

    id: str = ""
    url: str = ""
    category: str = ""
    filter: str = "all"


class ReadmeGenerateRequest(BaseModel):
    profile: Optional[ProfileCreate] = None
    about: Optional[AboutCreate] = None
    social_links: Optional[SocialLinksCreate] = None
    tech_stacks: List[TechStackCreate] = []
    github_settings: Optional[GitHubSettingsCreate] = None
    hero_banner: Optional[HeroBannerCreate] = None
    projects: List[ProjectCreate] = []
    education: List[EducationCreate] = []
    experience: List[ExperienceCreate] = []
    achievements: List[AchievementCreate] = []
    readme_layout: Optional[ReadmeLayoutSpec] = None
    widget_themes: Optional[Dict[str, WidgetThemeSpec]] = None


class ReadmeGenerateResponse(BaseModel):
    markdown: str
