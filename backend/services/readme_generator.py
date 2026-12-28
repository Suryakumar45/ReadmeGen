from schemas.schemas import ReadmeGenerateRequest
from services import widget_themes
import math
import re


# ------------------------------------------------------------------
# Fixed README palette
# ------------------------------------------------------------------
# There is no colour theme. GitHub READMEs cannot carry arbitrary CSS,
# so colour here means shields.io badge hexes and the "inherit" mode of
# the per-widget system (services/widget_themes.py). These are the
# values the generator shipped with, so existing READMEs keep their
# look - mirrored from PALETTE in frontend/js/readme-render.js.
# ------------------------------------------------------------------

PALETTE = {
    "primary": "8B5CF6", "secondary": "22D3EE", "link": "C084FC",
    "background": "0B0B0E", "text": "E4E4E7", "heading": "E9D5FF",
    "border": "3F3F46", "card": "16161A", "statsTheme": "radical",
}

_SAFE_URL_RE = re.compile(r"^(https?://|/|\.{1,2}/|#|mailto:)", re.IGNORECASE)

# Either a local repo asset (assets/banners/<category>/<name>.gif) or a
# strictly canonical, query-free https .gif. Both branches are built only
# from characters that are safe inside a Markdown link: the pattern
# deliberately excludes whitespace, ")", "&", "?" and "#" so the URL can
# never terminate the Markdown image early or need escaping - the emitted
# line is always exactly  ![Animated Developer Banner](URL)
# (\Z, not $: a trailing newline must not count as a match.)
_BANNER_URL_RE = re.compile(
    r"(?:assets/banners/[a-z0-9-]{1,40}/[a-z0-9-]{1,60}\.gif"
    r"|https://[A-Za-z0-9.-]+(?:/[A-Za-z0-9._~%-]+)*/[A-Za-z0-9._~-]+\.gif)\Z",
    re.IGNORECASE,
)

_SOCIAL_MAP = {
    "github": ("GitHub", "https://github.com/{}"),
    "linkedin": ("LinkedIn", "https://linkedin.com/in/{}"),
    "twitter": ("Twitter", "https://twitter.com/{}"),
    "instagram": ("Instagram", "https://instagram.com/{}"),
    "discord": ("Discord", "https://discord.com/users/{}"),
    "leetcode": ("LeetCode", "https://leetcode.com/{}"),
    "youtube": ("YouTube", "https://youtube.com/@{}"),
}


def _hero_banner(banner) -> str:
    """Markdown for the animated banner, or '' if there is nothing valid.

    Always first in the file so it renders as a header image on GitHub.
    Pinned outside the layout, exactly like the live preview.
    """
    if banner is None:
        return ""
    url = str(getattr(banner, "url", "") or "").strip()
    if not url or not _BANNER_URL_RE.match(url):
        return ""
    return f"![Animated Developer Banner]({url})"


def _escape_attr(text) -> str:
    """Escape a value for HTML text or a double-quoted attribute.

    Mirrors escapeHtml() in frontend/js/readme-render.js exactly - including
    leaving the apostrophe alone - so a generated README and the live preview
    can never drift on `'`, which html.escape() would render as &#x27;.
    """
    if not text:
        return ""
    return (str(text).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;").replace('"', "&quot;"))


def _escape_md(text) -> str:
    """Escape Markdown control characters, mirroring escapeMd() in
    frontend/js/readme-render.js."""
    if not text:
        return ""
    text = str(text).replace("\\", "\\\\")
    text = text.replace("[", "\\[").replace("]", "\\]")
    text = text.replace("*", "\\*").replace("_", "\\_")
    return text


def _clean_username(value) -> str:
    """Bare GitHub handle for widget and badge URLs.

    Mirrors cleanUsername() in frontend/js/readme-render.js exactly: trims,
    drops a leading "@" and unwraps a pasted github.com profile URL. The
    display name is never substituted - only the username identifies the
    account, so "@octocat" and "octocat" emit identical widget URLs.
    """
    if value is None:
        return ""
    u = str(value).strip()
    if not u:
        return ""
    u = re.sub(r"^@+\s*", "", u).strip()
    if re.match(r"^(?:https?://|www\.|github\.com/)", u, re.IGNORECASE):
        stripped = re.sub(r"^[a-z]+://", "", u, flags=re.IGNORECASE)
        stripped = re.sub(r"^www\.", "", stripped, flags=re.IGNORECASE)
        parts = re.split(r"[/?#]", stripped)
        # Only a github.com URL becomes a handle; anything else is left as
        # typed so the request keeps rejecting it as an invalid username.
        if parts and parts[0].lower() == "github.com":
            u = parts[1] if len(parts) > 1 else ""
    return re.sub(r"^@+\s*", "", u).strip()


def _safe_url(url: str) -> str:
    """Return a URL safe to place in an HTML attribute, or ''.

    Escapes quotes so a crafted value cannot break out of src="/href" and
    blocks javascript:/data: payloads, which GitHub would otherwise render.
    """
    if not url:
        return ""
    url = str(url).strip()
    if not url or not _SAFE_URL_RE.match(url):
        return ""
    return _escape_attr(url)


# ------------------------------------------------------------------
# Badges
# ------------------------------------------------------------------

TECH_MAP = {
    "python": "Python-3776AB", "javascript": "JavaScript-F7DF1E",
    "typescript": "TypeScript-3178C6", "java": "Java-ED8B00",
    "c++": "C%2B%2B-00599C", "c": "C-A8B9CC", "c#": "C%23-239120",
    "go": "Go-00ADD8", "rust": "Rust-DEA584", "php": "PHP-777BB4",
    "ruby": "Ruby-CC342D", "swift": "Swift-FA7343", "kotlin": "Kotlin-7F52FF",
    "html": "HTML-E34F26", "css": "CSS-1572B6",
    "react": "React-61DAFB", "vue.js": "Vue.js-4FC08D", "vue": "Vue.js-4FC08D",
    "angular": "Angular-DD0031", "svelte": "Svelte-FF3E00",
    "next.js": "Next.js-000000", "nextjs": "Next.js-000000",
    "node.js": "Node.js-339933", "nodejs": "Node.js-339933",
    "fastapi": "FastAPI-009688", "django": "Django-092E20",
    "flask": "Flask-000000", "express": "Express-000000",
    "spring": "Spring-6DB33F", "rails": "Rails-CC0000",
    "postgresql": "PostgreSQL-4169E1", "mysql": "MySQL-4479A1",
    "mongodb": "MongoDB-47A248", "redis": "Redis-DC382D",
    "sqlite": "SQLite-003B57",
    "aws": "AWS-FF9900", "google cloud": "Google%20Cloud-4285F4",
    "azure": "Azure-0089D6", "docker": "Docker-2496ED",
    "kubernetes": "Kubernetes-326CE5", "k8s": "Kubernetes-326CE5",
    "git": "Git-F05032", "github": "GitHub-181717",
    "gitlab": "GitLab-FC26D2", "figma": "Figma-F24E1E",
    "photoshop": "Photoshop-31A8FF", "linux": "Linux-FCC624",
    "nginx": "Nginx-009639", "graphql": "GraphQL-E10098",
    "tailwind css": "Tailwind%20CSS-06B6D4", "tailwindcss": "Tailwind%20CSS-06B6D4",
    "bootstrap": "Bootstrap-7952B3", "sass": "SASS-CC6699",
    "tensorflow": "TensorFlow-FF6F00", "pytorch": "PyTorch-EE4C2C",
    "dart": "Dart-0175C2", "flutter": "Flutter-02569B",
    "selenium": "Selenium-43B02A", "pytest": "pytest-0A9EDC",
    "jest": "Jest-C21325", "webpack": "Webpack-8DD6F9",
    "vite": "Vite-646CFF", "babel": "Babel-F5DB53",
    "npm": "npm-CB3837", "yarn": "Yarn-2C8EBB",
    "jenkins": "Jenkins-D24939", "terraform": "Terraform-7B42BC",
    "ansible": "Ansible-EE0000", "vscode": "VS%20Code-007ACC",
    "vim": "Vim-019833",
}

# Brand colours for skills that have no shields entry in TECH_MAP. Mirrors
# `COLORS` in frontend/js/tech-library.js so the exported README and the live
# preview tint the same badge; anything missing here falls back to the fixed
# palette, exactly like libraryColor() in readme-render.js.
TECH_COLORS = {
    ".net"            : "512BD2",
    ".net core"       : "512BD2",
    "advanced excel"  : "217346",
    "anaconda"        : "44A833",
    "android"         : "3DDC84",
    "android studio"  : "3DDC84",
    "angular"         : "DD0031",
    "ansible"         : "EE0000",
    "apache"          : "D22128",
    "apache spark"    : "E25A1C",
    "argocd"          : "EF7B4D",
    "asp.net"         : "512BD2",
    "astro"           : "BC52EE",
    "aws"             : "FF9900",
    "azure"           : "0078D4",
    "babel"           : "F9DC3C",
    "bash"            : "4EAA25",
    "bitbucket"       : "0052CC",
    "bootstrap"       : "7952B3",
    "c"               : "A8B9CC",
    "c#"              : "68217A",
    "c++"             : "00599C",
    "canva"           : "00C4CC",
    "cassandra"       : "1287B1",
    "chakra ui"       : "319795",
    "ci/cd"           : "FF6B00",
    "conda"           : "44A833",
    "css"             : "1572B6",
    "cypress"         : "17202C",
    "dart"            : "0175C2",
    "debian"          : "A81D33",
    "digitalocean"    : "0080FF",
    "django"          : "44B78B",
    "docker"          : "2496ED",
    "docker desktop"  : "2496ED",
    "dynamodb"        : "4053D3",
    "elasticsearch"   : "005571",
    "excel"           : "217346",
    "express.js"      : "B7B7B7",
    "fastapi"         : "009688",
    "figma"           : "F24E1E",
    "firebase"        : "FFCA28",
    "firestore"       : "FFA000",
    "flask"           : "A1A1A1",
    "flutter"         : "02569B",
    "git"             : "F05032",
    "github"          : "C9D1D9",
    "github actions"  : "2088FF",
    "gitlab"          : "FC6D26",
    "go"              : "00ADD8",
    "google cloud"    : "4285F4",
    "grafana"         : "F46800",
    "graphql"         : "E10098",
    "gunicorn"        : "29BEB0",
    "helm"            : "0F1689",
    "heroku"          : "4300D0",
    "html"            : "E34F26",
    "hugging face"    : "FFD21E",
    "insomnia"        : "4000BF",
    "intellij idea"   : "FE315D",
    "ionic"           : "3880FF",
    "java"            : "E76F00",
    "javascript"      : "F7DF1E",
    "jenkins"         : "D24939",
    "jest"            : "C21325",
    "jquery"          : "0769AD",
    "junit"           : "25A162",
    "jupyter"         : "F37726",
    "jupyter notebook": "F37726",
    "jupyterlab"      : "F37726",
    "kali linux"      : "557C94",
    "keras"           : "D00000",
    "kotlin"          : "7F52FF",
    "kubernetes"      : "326CE5",
    "laravel"         : "FF2D20",
    "less"            : "1A33CC",
    "linux"           : "FCC624",
    "looker"          : "4285F4",
    "looker studio"   : "4285F4",
    "mariadb"         : "003545",
    "material ui"     : "007FFF",
    "matlab"          : "FF6347",
    "matplotlib"      : "1F77B4",
    "microsoft excel" : "217346",
    "mongodb"         : "47A248",
    "mysql"           : "4479A1",
    "neo4j"           : "008C19",
    "netlify"         : "00C7B7",
    "next.js"         : "B7B7B7",
    "nginx"           : "009639",
    "node.js"         : "339933",
    "npm"             : "CB3837",
    "numpy"           : "4D77CF",
    "objective-c"     : "438EFF",
    "opencv"          : "5C3EE8",
    "oracle"          : "F80000",
    "owasp"           : "000000",
    "pandas"          : "E70488",
    "php"             : "777BB4",
    "pip"             : "3776AB",
    "playwright"      : "2EAD33",
    "plotly"          : "00CCBB",
    "pnpm"            : "F69220",
    "postgresql"      : "4169E1",
    "postman"         : "FF6C37",
    "power bi"        : "F2C811",
    "power pivot"     : "217346",
    "power query"     : "217346",
    "powershell"      : "5391FE",
    "prometheus"      : "E6522C",
    "pycharm"         : "3574A0",
    "pydantic"        : "E92262",
    "pyspark"         : "E25A1C",
    "pytest"          : "0A9EDC",
    "python"          : "3776AB",
    "pytorch"         : "EE4C2C",
    "react"           : "61DAFB",
    "react native"    : "61DAFB",
    "redis"           : "DC382D",
    "redux"           : "764ABC",
    "redux toolkit"   : "764ABC",
    "render"          : "46E3B7",
    "rest api"        : "4F9DFF",
    "ruby"            : "CC342D",
    "ruby on rails"   : "CC0000",
    "rust"            : "DEA584",
    "sass"            : "CC6699",
    "scala"           : "DC322D",
    "scikit-learn"    : "F7931E",
    "seaborn"         : "4C72B0",
    "selenium"        : "43B02A",
    "spacy"           : "09A3D8",
    "spring"          : "6DB33F",
    "spring boot"     : "6DB33F",
    "sql"             : "E38C00",
    "sql server"      : "CC2927",
    "sqlite"          : "6B8BC0",
    "supabase"        : "3ECF8E",
    "svelte"          : "FF3E00",
    "swagger"         : "85EA2D",
    "swift"           : "F05138",
    "tableau"         : "E97627",
    "tailwind css"    : "38BDF8",
    "tensorflow"      : "FF6F00",
    "terraform"       : "7B42BC",
    "typescript"      : "3178C6",
    "ubuntu"          : "E95420",
    "uvicorn"         : "009688",
    "vercel"          : "FFFFFF",
    "vim"             : "019733",
    "visual studio"   : "5C2D91",
    "vite"            : "646CFF",
    "vs code"         : "007ACC",
    "vue.js"          : "4FC08D",
    "webpack"         : "8DD6F9",
    "wireshark"       : "1679A7",
    "xcode"           : "147EFB",
    "yarn"            : "2C8EBB",
    "zustand"         : "443E38",
}


def _shield_text(text) -> str:
    """One shields.io segment: spaces and dashes escaped so the label
    survives the URL."""
    if text is None:
        text = ""
    return str(text).replace(" ", "%20").replace("-", "--").replace("_", "__")


def _simple_badge(label: str, color: str = "") -> str:
    """Single-segment badge: the label appears exactly once.

    `badge/label-color` draws one word. Passing the same text as both
    label and message (`badge/GitHub-GitHub-181717`) draws it twice, which
    is why every badge here uses a single segment.
    """
    color = color or PALETTE["primary"]
    return f"https://img.shields.io/badge/{_shield_text(label)}-{color}?style=flat"


def _social_badges(social, as_html: bool = False) -> str:
    """Social badges tinted with the fixed palette (GitHub keeps its
    accent so the row stays recognisable).

    `as_html` is for badges that land inside a centred HTML wrapper or a
    wrapper table cell: GitHub does not run Markdown through an HTML
    block, so [![GitHub](badge)](url) would print as literal text there.
    Outside a wrapper the Markdown form is kept, because it is what the
    exported file has always looked like.
    """
    badges = []

    def add(label: str, badge: str, link: str) -> None:
        if as_html:
            badges.append(f'<a href="{link}"><img src="{badge}" '
                          f'alt="{_escape_attr(label)}" /></a>')
        else:
            badges.append(f"[![{label}]({badge})]({link})")

    for field, (label, url_template) in _SOCIAL_MAP.items():
        value = getattr(social, field, "") or ""
        if not str(value).strip():
            continue
        raw = str(value)
        if re.match(r"^https?", raw, re.IGNORECASE):
            candidate = raw
        else:
            candidate = url_template.replace("{}", raw)
        link = _safe_url(candidate)
        if not link:
            continue
        color = PALETTE["link"] if field == "github" else PALETTE["primary"]
        add(label, _simple_badge(label, color), link)

    email = str(getattr(social, "email", "") or "")
    if email.strip():
        mail = _safe_url("mailto:" + email.strip())
        if mail:
            add("Email", _simple_badge("Email", PALETTE["secondary"]), mail)
    portfolio = str(getattr(social, "portfolio", "") or "")
    if portfolio.strip():
        raw = portfolio.strip()
        link = _safe_url(raw if re.match(r"^https?", raw, re.IGNORECASE)
                         else f"https://{raw}")
        if link:
            add("Portfolio", _simple_badge("Portfolio", PALETTE["secondary"]), link)
    return "\n".join(badges)


def _social_has(social) -> bool:
    """True when at least one social field carries a value - the gate
    socialSection() uses so an all-empty row is skipped."""
    for field in _SOCIAL_MAP:
        value = getattr(social, field, None)
        if value and str(value).strip():
            return True
    for field in ("email", "portfolio"):
        value = getattr(social, field, None)
        if value and str(value).strip():
            return True
    return False


def _tech_badges(tech_stacks, as_html: bool = False) -> str:
    """Tech badges: one word per badge, never "Python Python".

    A skill outside TECH_MAP still gets its brand colour from the central
    technology library (TECH_COLORS); only hand-typed custom ones fall
    back to the fixed palette.
    """
    badges = []
    seen = set()
    for tech in tech_stacks or []:
        technology = str(getattr(tech, "technology", "") or "")
        name = technology.strip().lower()
        if not name or name in seen:
            continue
        seen.add(name)
        if name in TECH_MAP:
            parts = TECH_MAP[name].split("-")
            color = parts.pop()
            label = "-".join(parts)
            badge = _simple_badge(label, color)
        else:
            color = TECH_COLORS.get(name) or PALETTE["primary"]
            badge = _simple_badge(technology, color)
        if as_html:
            badges.append(f'<img src="{badge}" alt="{_escape_attr(technology)}" />')
        else:
            badges.append(f"![{technology}]({badge})")
    return " ".join(badges)


# ------------------------------------------------------------------
# Centred blocks and headings (GitHub-compatible only)
# ------------------------------------------------------------------

# One shared centred-block rule, mirroring centered() in readme-render.js.
# A <div> is required whenever the inner markup is block-level: HTML parsers
# close a paragraph at the first <h1>/<h2>/<table>, so a <p align="center">
# holding the name would lose its alignment exactly where it matters most.
# Purely inline content (badges, a lone image, the footer) stays a <p>,
# because GitHub gives paragraphs a 10px bottom margin - that is what spaces
# stacked rows apart, where a run of divs renders flush.
_BLOCK_INNER_RE = re.compile(r"<(?:h[1-6]|p|div|table|ul|ol|blockquote|pre|hr)\b", re.IGNORECASE)


def _centered(inner: str) -> str:
    """Wrap content in a centred <div> or <p>, chosen by what it holds."""
    tag = "div" if _BLOCK_INNER_RE.search(inner) else "p"
    return f'<{tag} align="center">\n{inner}\n</{tag}>'


def _section_heading(title: str, center: bool) -> str:
    """Section title for the standalone Markdown view."""
    safe = _escape_md(title)
    return f'<h2 align="center">{safe}</h2>' if center else f"## {safe}"


def _html_heading(title: str, center: bool) -> str:
    """The same heading as GitHub-legal HTML, for the wrapper-cell view
    of a section: Markdown is never parsed inside a <td>, so a
    left-aligned "## Title" would print as literal text."""
    safe = _escape_attr(title)
    return f'<h2 align="center">{safe}</h2>' if center else f"<h2>{safe}</h2>"


def _card_table(rows: list, center) -> str:
    """Entries as a GitHub-rendered HTML table. `center` may be None to
    leave the table unaligned so a caller can decide."""
    cells = []
    for row in rows:
        cells.append("<tr>" + "".join(f"<td align=\"left\">{c}</td>" for c in row) + "</tr>")
    align = ' align="center"' if center else ""
    return f"<table{align}>" + "\n".join(cells) + "</table>"


# ------------------------------------------------------------------
# Per-section content
# ------------------------------------------------------------------
# Every section builds two views of itself:
# - md:   the standalone Markdown for when the section is alone in its
#         layout row;
# - html: the same section as GitHub-legal HTML for when it shares a
#         row inside a wrapper <td>, where GitHub parses no Markdown.
# A section with nothing to show returns None, and its row is skipped
# entirely - an arrangement never ships an empty gap.
# ------------------------------------------------------------------

def _profile_section(profile, center: bool):
    name = ""
    if profile is not None:
        name = profile.name or profile.github_username or ""
    if not name:
        return None
    title = _escape_md(profile.title) if profile.title else ""
    tagline_parts = []
    if profile.current_work:
        tagline_parts.append(_escape_md(profile.current_work))
    if profile.location:
        tagline_parts.append(f"📍 {_escape_md(profile.location)}")
    tagline = " · ".join(tagline_parts)

    if center:
        inner = [f"<h1>{_escape_md(name)}</h1>"]
        if title:
            inner.append(f"<h3>{title}</h3>")
        if tagline:
            inner.append(f"<p>{tagline}</p>")
        block = _centered("\n".join(inner))
        return {"md": block, "html": block}

    md = [f"# Hi, I'm {_escape_md(name)} 👋"]
    desc = []
    if title:
        desc.append(f"**{title}**")
    if profile.current_work:
        desc.append("Currently working on " + _escape_md(profile.current_work))
    if profile.location:
        desc.append(f"📍 {_escape_md(profile.location)}")
    if desc:
        md.append("\n" + "\n\n".join(desc))

    html = [f"<h1>Hi, I'm {_escape_attr(name)} 👋</h1>"]
    if profile.title:
        html.append(f"<p><strong>{_escape_attr(profile.title)}</strong></p>")
    if profile.current_work:
        html.append("<p>Currently working on " + _escape_attr(profile.current_work) + "</p>")
    if profile.location:
        html.append(f"<p>📍 {_escape_attr(profile.location)}</p>")
    return {"md": "\n\n".join(md), "html": "\n".join(html)}


def _social_section(social, center: bool):
    if social is None or not _social_has(social):
        return None
    html_badges = _social_badges(social, True)
    if center:
        block = _centered(html_badges)
        return {"md": block, "html": block}
    return {"md": "\n" + _social_badges(social, False) + "\n", "html": html_badges}


def _about_section(about, center: bool):
    if about is None:
        return None
    parts = []
    html_parts = []
    if about.bio:
        parts += [_section_heading("About Me", center), "", _escape_md(about.bio)]
        html_parts += [_html_heading("About Me", center),
                       "<p>" + _escape_attr(about.bio) + "</p>"]
    items = []
    if about.currently_learning:
        items.append((
            "- 🔭 I'm currently learning **" + _escape_md(about.currently_learning) + "**",
            "<li>🔭 I'm currently learning <strong>" +
            _escape_attr(about.currently_learning) + "</strong></li>",
        ))
    if about.currently_working_on:
        items.append((
            "- 🌱 I'm currently working on **" + _escape_md(about.currently_working_on) + "**",
            "<li>🌱 I'm currently working on <strong>" +
            _escape_attr(about.currently_working_on) + "</strong></li>",
        ))
    if about.looking_for:
        items.append((
            "- 👯 I'm looking to collaborate on **" + _escape_md(about.looking_for) + "**",
            "<li>👯 I'm looking to collaborate on <strong>" +
            _escape_attr(about.looking_for) + "</strong></li>",
        ))
    if about.interests:
        items.append((
            "- 💡 Interests: " + _escape_md(about.interests),
            "<li>💡 Interests: " + _escape_attr(about.interests) + "</li>",
        ))
    if items:
        parts.append("\n".join(item[0] for item in items))
        html_parts.append("<ul>" + "".join(item[1] for item in items) + "</ul>")
    if not parts:
        return None
    return {"md": "\n".join(parts), "html": "\n".join(html_parts)}


def _skills_section(tech_stacks, center: bool):
    if not tech_stacks:
        return None
    badges = _tech_badges(tech_stacks, False)
    if not badges:
        return None
    return {
        "md": _section_heading("Tech Stack", center) + "\n\n" + badges + "\n",
        "html": _html_heading("Tech Stack", center) + "\n<p>" +
                _tech_badges(tech_stacks, True) + "</p>",
    }


def _project_links(proj) -> str:
    """Card links as HTML: a card is a table cell and GitHub parses no
    Markdown inside it, so a project would show [Source](url)."""
    links = []
    gh = _safe_url(proj.github_url)
    live = _safe_url(proj.live_url)
    if gh:
        links.append(f'<a href="{gh}">Source</a>')
    if live:
        links.append(f'<a href="{live}">Live Demo</a>')
    return " · ".join(links)


def _project_card(proj) -> str:
    safe_name = _escape_md(proj.name)
    title_cell = f"<h3>{safe_name}</h3>"
    if proj.technologies:
        title_cell += (f"<br><img src=\"{_simple_badge('Stack', PALETTE['secondary'])}\""
                       " alt=\"\" />")
    body = []
    if proj.description:
        body.append(_escape_md(proj.description))
    if proj.technologies:
        body.append("<b>Technologies:</b> " + _escape_md(proj.technologies))
    links = _project_links(proj)
    if links:
        body.append(links)
    return _card_table([[title_cell, "<br>".join(body)]], None)


def _recenter_card(card_html: str, center: bool) -> str:
    """Align an unaligned card table for the standalone view; the first
    <table> is always the card itself."""
    if not center:
        return card_html
    return card_html.replace("<table>", '<table align="center">', 1)


def _projects_section(projects, center: bool):
    """Every entry is a card table; the divider between cards is a
    Markdown rule in the standalone form and an <hr> inside a wrapper
    cell, where GitHub parses no Markdown."""
    present = [p for p in (projects or []) if p.name]
    if not present:
        return None
    md_parts = [_section_heading("Projects", center), ""]
    html_parts = [_html_heading("Projects", center)]
    for proj in present:
        card = _project_card(proj)
        md_parts.append(_recenter_card(card, center))
        md_parts.append("\n---\n")
        html_parts.append(card)
        html_parts.append("<hr />")
    md = re.sub(r"\s+$", "", "\n".join(md_parts)) + "\n"
    html = re.sub(r"\s+$", "", "\n".join(html_parts))
    return {"md": md, "html": html}


def _experience_section(experience, center: bool):
    rows = []
    for exp in experience or []:
        if not exp.company and not exp.role:
            continue
        if exp.role and exp.company:
            title = f"{exp.role} at {exp.company}"
        else:
            title = exp.role or exp.company
        head = "<b>" + _escape_md(title) + "</b>"
        if exp.duration:
            head += "<br>📅 " + _escape_md(exp.duration)
        detail = []
        if exp.description:
            detail.append(_escape_md(exp.description))
        if exp.technologies:
            detail.append("<b>Technologies:</b> " + _escape_md(exp.technologies))
        rows.append([head, "<br>".join(detail)])
    if not rows:
        return None
    table = _card_table(rows, center)
    return {
        "md": _section_heading("Experience", center) + "\n\n" + table + "\n",
        "html": _html_heading("Experience", center) + "\n" + _card_table(rows, None),
    }


def _education_section(education, center: bool):
    rows = []
    for edu in education or []:
        if not edu.institution and not edu.degree:
            continue
        title_parts = []
        if edu.degree:
            title_parts.append(edu.degree)
        if edu.field:
            title_parts.append(f"in {edu.field}")
        edu_title = " ".join(title_parts) if title_parts else edu.institution
        head = "<b>" + _escape_md(edu_title) + "</b>"
        if edu.institution:
            head += "<br>" + _escape_md(edu.institution)
        detail = []
        if edu.year:
            detail.append("📅 " + _escape_md(edu.year))
        if edu.description:
            detail.append(_escape_md(edu.description))
        rows.append([head, "<br>".join(detail)])
    if not rows:
        return None
    table = _card_table(rows, center)
    return {
        "md": _section_heading("Education", center) + "\n\n" + table + "\n",
        "html": _html_heading("Education", center) + "\n" + _card_table(rows, None),
    }


def _achievements_section(achievements, center: bool):
    rows = []
    for ach in achievements or []:
        if not ach.title:
            continue
        link = _safe_url(ach.link)
        if link:
            title = f'<a href="{link}">{_escape_md(ach.title)}</a>'
        else:
            title = "<b>" + _escape_md(ach.title) + "</b>"
        rows.append([title, _escape_md(ach.description) if ach.description else ""])
    if not rows:
        return None
    table = _card_table(rows, center)
    return {
        "md": _section_heading("Achievements", center) + "\n\n" + table + "\n",
        "html": _html_heading("Achievements", center) + "\n" + _card_table(rows, None),
    }


# ------------------------------------------------------------------
# Widgets
# ------------------------------------------------------------------
# Each widget is its own layout section: its heading, its image and
# its own width inside whatever row it lands in. The visitor count
# badge stays headingless - it is conventionally a bare counter.
# ------------------------------------------------------------------

def _widget_img(url: str, alt: str, width=None) -> str:
    tag = f'<img src="{_escape_attr(url)}" alt="{_escape_attr(alt)}"'
    if width:
        tag += f' width="{width}"'
    return tag + " />"


def _image_row(imgs: list, center: bool) -> str:
    return ('<p align="center">' if center else "<p>") + "\n" + "\n".join(imgs) + "\n</p>"


def _icon_heading(emoji: str, title: str, center: bool):
    """The extra/trophy Icon dropdowns decorate the section heading,
    exactly like the activity graph heading. Both forms are produced:
    `md` for the standalone Markdown, `html` for the wrapper-cell view,
    where Markdown is never parsed."""
    md = _section_heading(title, center)
    html = _html_heading(title, center)
    if not emoji:
        return md, html
    return (md.replace(title, emoji + " " + title, 1),
            html.replace(title, emoji + " " + title, 1))


def _widget_sections(username: str, center: bool, widget_state, gh) -> dict:
    out = {}
    if not username:
        return out
    urls = widget_themes.build(username, gh, widget_state, PALETTE)
    if not urls:
        return out

    cfgs = widget_themes.normalize(widget_state)
    extra = widget_themes.resolve("extra", cfgs["extra"], PALETTE)
    trophies = widget_themes.resolve("trophies", cfgs["trophies"], PALETTE)

    if "stats" in urls:
        md, html = _icon_heading(extra["icon"]["emoji"], "GitHub Stats", center)
        _alt = (extra["icon"]["emoji"] + " ") if extra["icon"]["emoji"] else ""
        out["github-stats"] = {
            "widget": True, "url": urls["stats"], "alt": _alt + "GitHub Stats",
            "heading": md, "headingHtml": html,
        }
    if "languages" in urls:
        out["top-languages"] = {
            "widget": True, "url": urls["languages"], "alt": "Top Languages",
            "heading": _section_heading("Top Languages", center),
            "headingHtml": _html_heading("Top Languages", center),
        }
    if "streak" in urls:
        out["contribution-streak"] = {
            "widget": True, "url": urls["streak"], "alt": "GitHub Streak",
            "heading": _section_heading("Contribution Stats", center),
            "headingHtml": _html_heading("Contribution Stats", center),
        }
    if "trophies" in urls:
        md, html = _icon_heading(trophies["icon"]["emoji"], "GitHub Trophies", center)
        _alt = (trophies["icon"]["emoji"] + " ") if trophies["icon"]["emoji"] else ""
        out["github-trophies"] = {
            "widget": True, "url": urls["trophies"], "alt": _alt + "GitHub Trophies",
            "heading": md, "headingHtml": html,
        }
    if "visitors" in urls:
        out["profile-views"] = {
            "widget": True, "url": urls["visitors"], "alt": "Profile Views",
            "heading": None, "headingHtml": None,
        }
    if "graph" in urls:
        out["contribution-graph"] = {
            "widget": True, "url": urls["graph"],
            "alt": _escape_attr(username) + "'s github activity graph",
            "heading": _section_heading("Contribution Graph", center),
            "headingHtml": _html_heading("Contribution Graph", center),
        }
    return out


# ------------------------------------------------------------------
# Layout (mirrors frontend/js/readme-layout.js)
# ------------------------------------------------------------------
# The arrangement the generator ships with, matching the reading order
# the builder has always produced: the stats pair together, the other
# widgets keep their own rows. The hero banner and the footer are
# pinned outside the layout.
# ------------------------------------------------------------------

LAYOUT_SECTION_IDS = [
    "profile", "social-links", "about", "skills",
    "github-stats", "top-languages", "contribution-streak",
    "contribution-graph", "github-trophies", "profile-views",
    "projects", "experience", "education", "achievements",
]
LAYOUT_SECTION_ID_SET = set(LAYOUT_SECTION_IDS)

WIDTH_IDS = {"auto", "full", "half", "third"}

DEFAULT_ROWS = [
    [{"id": "profile", "width": "full"}],
    [{"id": "social-links", "width": "full"}],
    [{"id": "about", "width": "full"}],
    [{"id": "skills", "width": "full"}],
    [{"id": "github-stats", "width": "half"}, {"id": "top-languages", "width": "half"}],
    [{"id": "contribution-streak", "width": "auto"}],
    [{"id": "github-trophies", "width": "auto"}],
    [{"id": "profile-views", "width": "auto"}],
    [{"id": "contribution-graph", "width": "full"}],
    [{"id": "projects", "width": "full"}],
    [{"id": "education", "width": "full"}],
    [{"id": "experience", "width": "full"}],
    [{"id": "achievements", "width": "full"}],
]


def _normalize_layout(spec) -> dict:
    """Validate a stored or incoming spec. Unknown section ids, duplicate
    sections and unknown widths are dropped rather than rejected, and
    sections missing from an older save are appended so every section
    stays reachable. Never raises - mirrors ReadmeLayout.normalize()."""
    alignment = "left" if (spec is not None and getattr(spec, "alignment", None) == "left") \
        else "centered"
    preset = getattr(spec, "preset", "") if spec is not None else ""
    if not isinstance(preset, str):
        preset = ""
    rows_in = getattr(spec, "rows", None) if spec is not None else None
    if rows_in is None:
        rows_in = DEFAULT_ROWS
    seen = set()
    out = []
    for row in rows_in:
        if not isinstance(row, (list, tuple)):
            continue
        items = []
        for it in row:
            if isinstance(it, dict):
                item_id = it.get("id")
                width = it.get("width")
            else:
                item_id = getattr(it, "id", None)
                width = getattr(it, "width", None)
            if not item_id or item_id not in LAYOUT_SECTION_ID_SET or item_id in seen:
                continue
            seen.add(item_id)
            items.append({"id": item_id, "width": width if width in WIDTH_IDS else "full"})
        if items:
            out.append(items)
    for section_id in LAYOUT_SECTION_IDS:
        if section_id not in seen:
            out.append([{"id": section_id, "width": "full"}])
    return {"alignment": alignment, "preset": preset, "rows": out}


def _single_pct(width) -> str:
    """Width of a section that is alone in its row: full takes the whole
    row, half and third keep their declared share, auto keeps the card's
    natural size (no width attribute)."""
    if width == "full":
        return "100"
    if width == "half":
        return "49"
    if width == "third":
        return "32.6"
    return None


def _row_pcts(widths: list) -> list:
    """Widths for a shared row. Members scale among themselves: a row
    whose declared widths add up to at most one row keeps them as
    declared (two halves = the classic 49%/49% pair), and an overfull
    row scales its members down proportionally so 98% of the row is used
    and the whitespace between the images is the gutter. `auto` members
    are left at their natural size and never take part in the scaling."""
    fractions = {"full": 1, "half": 0.5, "third": 1 / 3}
    fr = [fractions[w] if w in fractions else None for w in widths]
    total = sum(value for value in fr if value)
    out = []
    for value in fr:
        if value is None:
            out.append(None)
            continue
        v = value * 98 if total <= 1 else (value / total) * 98
        out.append("%g" % (math.floor(v * 10) / 10))
    return out


def _render_row(entries: list, center: bool) -> str:
    """One visual row out of the sections that landed in it:
    - a lone widget is a heading plus a paragraph holding the image at
      the row's width (never a one-cell table);
    - a lone block is its standalone Markdown;
    - any shared row is a wrapper table with one cell per section, the
      cell width carrying the declared share. GitHub draws borders on
      every table cell, so a shared row reads as a small grid. Cell
      content is the wrapper-safe HTML form, because GitHub parses no
      Markdown inside a <td>."""
    if len(entries) == 1:
        entry = entries[0]
        if entry.get("widget"):
            pct = _single_pct(entry["width"])
            img = _widget_img(entry["url"], entry["alt"], pct + "%" if pct else None)
            return (entry["heading"] + "\n\n" if entry["heading"] else "") + \
                _image_row([img], center)
        return entry["md"]
    pcts = _row_pcts([e["width"] for e in entries])
    tds = []
    for index, entry in enumerate(entries):
        pct = pcts[index]
        if entry.get("widget"):
            inner = (entry["headingHtml"] + "\n" if entry["headingHtml"] else "") + \
                _widget_img(entry["url"], entry["alt"], None)
        else:
            inner = entry.get("html") or entry["md"]
        td = "<td" + (' align="center"' if center else ' align="left"')
        if pct:
            td += f' width="{pct}%"'
        tds.append(td + ">" + inner + "</td>")
    align = ' align="center"' if center else ""
    return f"<table{align}><tr>" + "".join(tds) + "</tr></table>"


# ------------------------------------------------------------------
# Main entry point
# ------------------------------------------------------------------

def generate_readme(data: ReadmeGenerateRequest) -> str:
    sections = []
    layout = _normalize_layout(getattr(data, "readme_layout", None))
    center = layout["alignment"] != "left"

    profile = data.profile

    # One cleaned handle feeds the greeting, the social badges and every
    # widget URL, so "@octocat" and " octocat " both emit
    # username=octocat. Applied to the request object so the exported
    # file and the live preview stay in step.
    if profile is not None and profile.github_username:
        cleaned = _clean_username(profile.github_username)
        if cleaned != profile.github_username:
            profile.github_username = cleaned
    username = profile.github_username if profile is not None else ""

    # The hero banner is the very first thing in the file, above the
    # name, so it reads as a header image on GitHub. Pinned outside the
    # layout, emitted as plain Markdown.
    banner = _hero_banner(data.hero_banner)
    if banner:
        sections.append(banner)

    widgets = _widget_sections(username, center, data.widget_themes, data.github_settings)
    built = {
        "profile": _profile_section(profile, center),
        "social-links": _social_section(data.social_links, center),
        "about": _about_section(data.about, center),
        "skills": _skills_section(data.tech_stacks, center),
        "github-stats": widgets.get("github-stats"),
        "top-languages": widgets.get("top-languages"),
        "contribution-streak": widgets.get("contribution-streak"),
        "contribution-graph": widgets.get("contribution-graph"),
        "github-trophies": widgets.get("github-trophies"),
        "profile-views": widgets.get("profile-views"),
        "projects": _projects_section(data.projects, center),
        "experience": _experience_section(data.experience, center),
        "education": _education_section(data.education, center),
        "achievements": _achievements_section(data.achievements, center),
    }

    for row in layout["rows"]:
        entries = []
        for item in row:
            entry = {"width": item["width"]}
            content = built.get(item["id"])
            if content:
                entry.update(content)
            if entry.get("url") or entry.get("md") or entry.get("html"):
                entries.append(entry)
        if entries:
            sections.append(_render_row(entries, center))

    if center:
        sections.append(_centered(
            f'<img src="{_simple_badge("README Generator", PALETTE["primary"])}" '
            'alt="Generated with README Generator" />\n'
            '<sub>Generated with <a href="https://github.com">README Generator</a></sub>'))
    else:
        sections.append("\n---\n*Generated with [README Generator](https://github.com)*")

    return "\n\n".join(sections)
