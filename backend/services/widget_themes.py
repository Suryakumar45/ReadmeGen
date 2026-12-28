"""Per-widget theme system, backend mirror of frontend/js/widget-themes.js.

One shared, non-hard-coded theme system drives every widget of the GitHub
section of the generated README:

    stats       GitHub Stats card
    languages   Top Languages card
    streak      GitHub Streak card
    trophies    GitHub Trophies
    visitors    Visitor count badge
    extra       Activity graph ("Additional Stuff")

Every widget owns the same core configuration (theme, background, border,
five colour slots, custom colour overrides) plus a few component-specific
fields.  The exported Markdown and the live preview must agree byte for
byte, so this module is a line-for-line port of the JavaScript reference:
same preset table, same normalisation, same query parameter order, same
`encodeURIComponent` rules.

Colour parameters are only emitted when the widget left "inherit" mode, so
an untouched configuration reproduces the historical output exactly.
"""

from urllib.parse import quote

WIDGET_COMPONENTS = ["stats", "languages", "streak", "trophies", "visitors", "extra"]

WIDGET_COMPONENT_LABELS = {
    "stats": "GitHub Stats",
    "languages": "Top Languages",
    "streak": "GitHub Streak",
    "trophies": "GitHub Trophies",
    "visitors": "Visitor Count",
    "extra": "Additional Stuff",
}

WIDGET_COLOR_SLOTS = [
    ("background", "Background"),
    ("text", "Text"),
    ("title", "Title"),
    ("border", "Border"),
    ("accent", "Accent"),
]

WIDGET_PRESET_ORDER = [
    "inherit",
    "dark", "light", "purple", "blue", "green", "cyan",
    "dracula", "radical", "gruvbox", "tokyonight", "nord", "monokai",
    "cyberpunk", "neon", "ocean", "midnight", "forest", "sunset",
    "purple-haze", "crimson", "minimal-dark", "minimal-light",
    "catppuccin", "custom",
]


def _wp(pid, label, description, bg, text, title, border, accent, st, sk, tp):
    return {
        "id": pid,
        "label": label,
        "description": description,
        "colors": {
            "background": bg, "text": text, "title": title,
            "border": border, "accent": accent,
        },
        "stats_theme": st,
        "streak_theme": sk,
        "trophy_theme": tp,
    }


WIDGET_PRESET_LIST = [
    _wp("inherit", "README Theme", "Follow the active README theme",
        "#0b0b0e", "#e4e4e7", "#e9d5ff", "#3f3f46", "#8b5cf6",
        "radical", "radical", "radical"),
    _wp("dark", "Dark", "Classic GitHub dark surface",
        "#0d1117", "#c9d1d9", "#58a6ff", "#30363d", "#58a6ff",
        "dark", "dark", "onedark"),
    _wp("light", "Light", "Clean GitHub light surface",
        "#ffffff", "#24292f", "#0969da", "#d0d7de", "#0969da",
        "light", "github-light", "chalk"),
    _wp("purple", "Purple", "Deep violet with a bright lilac accent",
        "#1b1035", "#e9d5ff", "#c084fc", "#4c1d95", "#a855f7",
        "radical", "radical", "radical"),
    _wp("blue", "Blue", "Corporate navy and electric blue",
        "#0a192f", "#c9d8ff", "#58a6ff", "#1f3a5f", "#3b82f6",
        "cobalt", "cobalt", "nord"),
    _wp("green", "Green", "Emerald on near-black",
        "#07200f", "#c6f6d5", "#4ade80", "#14532d", "#22c55e",
        "merko", "merko", "matrix"),
    _wp("cyan", "Cyan", "Ice cold aqua highlights",
        "#04212a", "#cffafe", "#22d3ee", "#155e75", "#06b6d4",
        "dark", "cobalt", "algolia"),
    _wp("dracula", "Dracula", "The Dracula colour scheme",
        "#282a36", "#f8f8f2", "#ff79c6", "#44475a", "#bd93f9",
        "dracula", "dracula", "dracula"),
    _wp("radical", "Radical", "Magenta and mint, high energy",
        "#141321", "#a9fef7", "#fe428d", "#413b6d", "#f8d847",
        "radical", "radical", "radical"),
    _wp("gruvbox", "Gruvbox", "Retro groove warm tones",
        "#282828", "#ebdbb2", "#83a598", "#504945", "#fabd2f",
        "gruvbox", "gruvbox", "gruvbox"),
    _wp("tokyonight", "Tokyo Night", "Night city blues and violets",
        "#1a1b26", "#a9b1d6", "#7aa2f7", "#3b4261", "#bb9af7",
        "tokyonight", "tokyonight", "tokyonight"),
    _wp("nord", "Nord", "Arctic, north-blue palette",
        "#2e3440", "#d8dee9", "#88c0d0", "#4c566a", "#81a1c1",
        "nord", "nord", "nord"),
    _wp("monokai", "Monokai", "Editor classic, green and pink",
        "#272822", "#f8f8f2", "#a6e22e", "#49483e", "#f92672",
        "monokai", "monokai", "monokai"),
    _wp("cyberpunk", "Cyberpunk", "Neon magenta on deep indigo",
        "#0d0221", "#00f0ff", "#ff2a9d", "#2a0f4d", "#ff2a9d",
        "synthwave", "synthwave", "radical"),
    _wp("neon", "Neon", "Terminal green on pure black",
        "#000000", "#00ff9c", "#39ff14", "#0f3d2e", "#39ff14",
        "synthwave", "neon-dark", "matrix"),
    _wp("ocean", "Ocean", "Calm navy with cyan surf",
        "#041824", "#cffafe", "#22d3ee", "#134e5f", "#06b6d4",
        "dark", "ocean-dark", "algolia"),
    _wp("midnight", "Midnight", "Deep space blue with soft gold",
        "#0a1120", "#dbe4f0", "#60a5fa", "#1e3a5f", "#3b82f6",
        "tokyonight", "cobalt", "nord"),
    _wp("forest", "Forest", "Pine green, quiet and focused",
        "#0b1f14", "#d1fae5", "#34d399", "#14532d", "#10b981",
        "merko", "garden", "matrix"),
    _wp("sunset", "Sunset", "Warm orange into red",
        "#1a0b06", "#ffedd5", "#fb923c", "#7c2d12", "#f97316",
        "gruvbox", "sunset-gradient", "juicyfresh"),
    _wp("purple-haze", "Purple Haze", "Lavender haze, dreamy purple",
        "#16091f", "#f3e8ff", "#d946ef", "#581c87", "#a855f7",
        "shades-of-purple", "shades-of-purple", "radical"),
    _wp("crimson", "Crimson", "Blood red on dark maroon",
        "#2a0a12", "#ffe4e6", "#fb7185", "#881337", "#e11d48",
        "radical", "blood", "juicyfresh"),
    _wp("minimal-dark", "Minimal Dark", "Almost monochrome dark",
        "#16161a", "#d4d4d8", "#fafafa", "#3f3f46", "#a1a1aa",
        "dark", "dark", "flat"),
    _wp("minimal-light", "Minimal Light", "Almost monochrome light",
        "#ffffff", "#3f3f46", "#18181b", "#d4d4d8", "#71717a",
        "default", "default", "flat"),
    _wp("catppuccin", "Catppuccin", "Soft pastel macchiato",
        "#1e1e2e", "#cdd6f4", "#cba6f7", "#45475a", "#89b4fa",
        "onedark", "catppuccin-mocha", "dark_dimmed"),
    _wp("custom", "Custom", "Your own colour combination",
        "#16161a", "#e4e4e7", "#a78bfa", "#3f3f46", "#8b5cf6",
        "radical", "dark", "flat"),
]

WIDGET_PRESETS = {p["id"]: p for p in WIDGET_PRESET_LIST}

WIDGET_STATS_THEMES = {
    "light", "dark", "default", "radical", "merko", "gruvbox",
    "tokyonight", "onedark", "cobalt", "synthwave", "highcontrast",
    "dracula", "monokai", "nord", "vue", "vue-dark", "shades-of-purple",
    "nightowl", "solarized-light", "solarized-dark", "gotham",
    "material-palenight", "algolia", "great-gatsby", "darcula", "bear",
    "a11y-dark", "midnight-purple", "calm", "omni", "react", "jolly",
    "maroongold", "yeblu", "blueberry", "slateorange", "kacho-ga",
    "ads-juicy-fresh", "black-ice", "soft-green", "blood", "city-lights",
    "earth", "deepblue", "ayu-light", "javascript", "github-dark",
    "github-dark-blue", "github-light", "elegant", "hacker", "garden",
    "apprentice", "rose", "sunset-gradient", "ambient-gradient",
    "catppuccin-latte", "catppuccin-mocha", "discord", "aura",
    "one-dark-pro", "panda", "cobalt2", "swift", "date-night", "outrun",
    "ocean-dark", "meta-light", "meta-dark", "windows-dark", "sea",
    "violet-dark", "horizon", "modern-lilac", "halloween", "iceberg",
    "vision-friendly-dark", "ayu-mirage", "graywhite",
}

WIDGET_STREAK_THEMES = {
    "default", "dark", "highcontrast", "transparent", "radical", "merko",
    "gruvbox", "gruvbox-duo", "tokyonight", "tokyonight-duo", "onedark",
    "onedark-duo", "cobalt", "synthwave", "dracula", "monokai", "vue",
    "vue-dark", "shades-of-purple", "nightowl", "buefy", "blue-green",
    "algolia", "great-gatsby", "darcula", "bear", "solarized-dark",
    "solarized-light", "chartreuse-dark", "nord", "gotham", "material",
    "material-palenight", "graywhite", "vision-friendly-dark", "ayu-mirage",
    "midnight-purple", "calm", "flag-india", "omni", "react", "jolly",
    "maroongold", "yeblu", "blueberry", "slateorange", "kacho-ga",
    "ads-juicy-fresh", "black-ice", "soft-green", "blood", "blood-dark",
    "neon-dark", "city-lights", "earth", "deepblue", "ayu-light",
    "javascript", "javascript-dark", "github-dark", "github-dark-blue",
    "github-light", "elegant", "leafy", "navy-gear", "hacker", "garden",
    "icegray", "yellowdark", "windows-dark", "python-dark", "sea",
    "violet-dark", "horizon", "modern-lilac", "halloween", "violet-punch",
    "rising-sun", "gruvbox-light", "outrun", "ocean-dark", "discord-old-blurple",
    "aura-dark", "panda", "cobalt2", "swift", "aura", "apprentice",
    "moltack", "codestackr", "rose", "date-night", "one-dark-pro",
    "sunset-gradient", "ocean-gradient", "ambient-gradient",
    "catppuccin-latte", "catppuccin-frappe", "catppuccin-macchiato",
    "catppuccin-mocha", "burnt-neon", "github-dark-dimmed", "blue-navy",
    "carbonfox", "dawnfox", "dayfox", "duskfox", "nightfox", "nordfox",
    "terafox", "iceberg", "dark-minimalist", "telegram", "taiga",
    "microsoft", "microsoft-dark", "hacker-inverted", "vitesse",
    "everforest-dark", "nord-aurora", "dark-aura", "everforest-light",
    "oceanic-next", "sakura-x", "kanagawa-paper",
}

WIDGET_TROPHY_THEMES = {
    "flat", "onedark", "gruvbox", "dracula", "monokai", "chalk", "nord",
    "alduin", "darkhub", "juicyfresh", "buddhism", "oldie", "radical",
    "onestar", "discord", "algolia", "gitdimmed", "tokyonight", "matrix",
    "apprentice", "dark_dimmed", "dark_lover", "kimbie_dark", "aura",
}

WIDGET_TROPHY_COLORS = [
    {"id": "theme", "label": "Theme", "theme": None},
    {"id": "cyan", "label": "Cyan", "theme": "algolia"},
    {"id": "blue", "label": "Blue", "theme": "nord"},
    {"id": "green", "label": "Green", "theme": "matrix"},
    {"id": "yellow", "label": "Yellow", "theme": "alduin"},
    {"id": "orange", "label": "Orange", "theme": "gruvbox"},
    {"id": "red", "label": "Red", "theme": "juicyfresh"},
    {"id": "pink", "label": "Pink", "theme": "discord"},
    {"id": "purple", "label": "Purple", "theme": "radical"},
    {"id": "white", "label": "White", "theme": "chalk"},
]

WIDGET_BADGE_STYLES = [
    {"id": "flat", "label": "Flat"},
    {"id": "flat-square", "label": "Flat Square"},
    {"id": "plastic", "label": "Plastic"},
    {"id": "for-the-badge", "label": "For the Badge"},
    {"id": "social", "label": "Social"},
    {"id": "default", "label": "Default"},
]

WIDGET_BADGE_COLORS = [
    {"id": "theme", "label": "Theme", "color": None},
    {"id": "cyan", "label": "Cyan", "color": "#22d3ee"},
    {"id": "blue", "label": "Blue", "color": "#3b82f6"},
    {"id": "green", "label": "Green", "color": "#22c55e"},
    {"id": "yellow", "label": "Yellow", "color": "#eab308"},
    {"id": "orange", "label": "Orange", "color": "#f97316"},
    {"id": "red", "label": "Red", "color": "#ef4444"},
    {"id": "pink", "label": "Pink", "color": "#ec4899"},
    {"id": "purple", "label": "Purple", "color": "#a855f7"},
    {"id": "white", "label": "White", "color": "#ffffff"},
    {"id": "black", "label": "Black", "color": "#000000"},
]

WIDGET_ICONS = [
    {"id": "default", "label": "Default", "emoji": ""},
    {"id": "chart", "label": "Chart", "emoji": "\U0001f4ca"},
    {"id": "trophy", "label": "Trophy", "emoji": "\U0001f3c6"},
    {"id": "star", "label": "Star", "emoji": "⭐"},
    {"id": "medal", "label": "Medal", "emoji": "\U0001f396\ufe0f"},
    {"id": "fire", "label": "Fire", "emoji": "\U0001f525"},
    {"id": "rocket", "label": "Rocket", "emoji": "\U0001f680"},
    {"id": "hundred", "label": "Hundred", "emoji": "\U0001f4af"},
    {"id": "globe", "label": "Globe", "emoji": "\U0001f310"},
    {"id": "laptop", "label": "Laptop", "emoji": "\U0001f4bb"},
    {"id": "keyboard", "label": "Keyboard", "emoji": "\U0001f524"},
]

WIDGET_LANG_LAYOUTS = [
    {"id": "horizontal", "label": "Horizontal", "layout": "normal"},
    {"id": "vertical", "label": "Vertical", "layout": "donut-vertical"},
    {"id": "compact", "label": "Compact", "layout": "compact"},
    {"id": "cards", "label": "Cards", "layout": "donut"},
]

WIDGET_STATS_ROWS = [
    {"key": "stars", "label": "Total Stars", "hide": "stars"},
    {"key": "commits", "label": "Total Commits", "hide": "commits"},
    {"key": "prs", "label": "Total PRs", "hide": "prs"},
    {"key": "issues", "label": "Total Issues", "hide": "issues"},
    {"key": "contributions", "label": "Contributions", "hide": "contribs"},
]

_HEX6_RE = r"^#?(?:[0-9a-fA-F]{6})$"


def is_hex(value) -> bool:
    import re
    return bool(re.match(_HEX6_RE, str(value or "").strip()))


def norm_hex(value, fallback: str = "#000000") -> str:
    """Lowercase '#rrggbb' - the canonical stored form."""
    import re
    m = re.match(r"^#?([0-9a-fA-F]{6})$", str(value or "").strip())
    if m:
        return "#" + m.group(1).lower()
    fb = str(fallback or "#000000")
    m = re.match(r"^#?([0-9a-fA-F]{6})$", fb.strip())
    return "#" + (m.group(1) if m else "000000").lower()


def url_hex(value, fallback: str = "#000000") -> str:
    """Lowercase 'rrggbb' with no leading '#', as query parameters want."""
    return norm_hex(value, fallback)[1:]


def parse_hex(value):
    """Mirror of WidgetThemes.parseHex: '#abc' / '#abcdef' (any case) ->
    canonical '#rrggbb', otherwise None so a bad entry is never stored."""
    import re
    raw = str(value or "").strip()
    six = re.match(r"^#?([0-9a-fA-F]{6})$", raw)
    if six:
        return "#" + six.group(1).lower()
    three = re.match(r"^#?([0-9a-fA-F]{3})$", raw)
    if three:
        body = three.group(1).lower()
        return "#" + "".join(c * 2 for c in body)
    return None


def pick(value, allowed, fallback):
    return value if value in allowed else fallback


def clone(obj):
    import copy
    return copy.deepcopy(obj)


# ------------------------------------------------------------------
# service theme mapping (README theme id -> one of the service's own
# theme vocabularies)
# ------------------------------------------------------------------

def stats_theme_of(theme_id):
    return pick(theme_id, WIDGET_STATS_THEMES, "dark")


def streak_theme_of(theme_id):
    if theme_id == "light":
        return "github-light"
    return pick(theme_id, WIDGET_STREAK_THEMES, "dark")


def trophy_theme_of(theme_id):
    mapping = {
        "light": "chalk", "dark": "onedark", "default": "flat",
        "radical": "radical", "merko": "flat", "gruvbox": "gruvbox",
        "tokyonight": "tokyonight", "onedark": "onedark", "cobalt": "flat",
        "synthwave": "aura", "highcontrast": "chalk", "dracula": "dracula",
        "nord": "nord", "monokai": "monokai", "shades_of_purple": "radical",
    }
    if theme_id in mapping:
        return mapping[theme_id]
    return pick(theme_id, WIDGET_TROPHY_THEMES, "flat")


def icon_of(icon_id):
    for icon in WIDGET_ICONS:
        if icon["id"] == icon_id:
            return icon
    return WIDGET_ICONS[0]


# ------------------------------------------------------------------
# defaults / normalisation
# ------------------------------------------------------------------

def defaults(component: str) -> dict:
    cfg = {
        "theme": "inherit",
        "background": True,
        "border": True,
        "colors": {},
        "custom_colors": {},
    }
    if component == "stats":
        cfg["lifetime_commits"] = False
        cfg["private_commits"] = False
        cfg["stats"] = {"stars": True, "commits": True, "prs": True,
                        "issues": True, "contributions": True}
    elif component == "languages":
        # The default matches the card this generator shipped with before the
        # per-widget system existed.
        cfg["layout"] = "compact"
        cfg["icon"] = "default"
    elif component == "streak":
        # Nothing to default: streak arrangement is a layout-editor
        # concern (section order/width), not a widget one.
        pass
    elif component == "trophies":
        cfg["color"] = "theme"
        cfg["icon"] = "default"
    elif component == "visitors":
        cfg["color"] = "theme"
        cfg["style"] = "flat"
    elif component == "extra":
        cfg["icon"] = "default"
    return cfg


def _as_dict(value) -> dict:
    """Accept either a plain dict or a pydantic model and give back a dict."""
    if isinstance(value, dict):
        return value
    if value is None:
        return {}
    for name in ("model_dump", "dump", "dict"):
        method = getattr(value, name, None)
        if callable(method):
            try:
                return method()
            except TypeError:
                pass
    try:
        return dict(vars(value))
    except TypeError:
        return {}


def normalize_component(component: str, raw) -> dict:
    cfg = defaults(component)
    src = _as_dict(raw)

    theme = src.get("theme")
    cfg["theme"] = theme if theme in WIDGET_PRESETS else "inherit"
    if "background" in src and src["background"] is not None:
        cfg["background"] = bool(src["background"])
    if "border" in src and src["border"] is not None:
        cfg["border"] = bool(src["border"])

    colors = {}
    for key, _label in WIDGET_COLOR_SLOTS:
        value = (src.get("colors") or {}).get(key)
        if is_hex(value):
            colors[key] = norm_hex(value, cfg["colors"].get(key, "#000000"))
    cfg["colors"] = colors

    custom = {}
    for key, _label in WIDGET_COLOR_SLOTS:
        value = (src.get("custom_colors") or {}).get(key)
        if is_hex(value):
            custom[key] = norm_hex(value, "#000000")
    cfg["custom_colors"] = custom

    if component == "stats":
        cfg["lifetime_commits"] = bool(src.get("lifetime_commits"))
        cfg["private_commits"] = bool(src.get("private_commits"))
        src_stats = src.get("stats") or {}
        for row in WIDGET_STATS_ROWS:
            value = src_stats.get(row["key"])
            cfg["stats"][row["key"]] = True if value is None else bool(value)
    elif component == "languages":
        cfg["layout"] = pick(src.get("layout"),
                             ["horizontal", "vertical", "compact", "cards"],
                             "compact")
        cfg["icon"] = pick(src.get("icon"),
                           [i["id"] for i in WIDGET_ICONS], "default")
    elif component == "streak":
        # No per-widget arrangement: section order and width belong
        # to the layout editor.
        pass
    elif component == "trophies":
        cfg["color"] = pick(src.get("color"),
                            [c["id"] for c in WIDGET_TROPHY_COLORS], "theme")
        cfg["icon"] = pick(src.get("icon"),
                           [i["id"] for i in WIDGET_ICONS], "default")
    elif component == "visitors":
        cfg["color"] = pick(src.get("color"),
                            [c["id"] for c in WIDGET_BADGE_COLORS], "theme")
        cfg["style"] = pick(src.get("style"),
                            [s["id"] for s in WIDGET_BADGE_STYLES], "flat")
    elif component == "extra":
        cfg["icon"] = pick(src.get("icon"),
                           [i["id"] for i in WIDGET_ICONS], "default")
    return cfg


def normalize(raw) -> dict:
    src = _as_dict(raw)
    return {c: normalize_component(c, src.get(c)) for c in WIDGET_COMPONENTS}


# ------------------------------------------------------------------
# resolution against the active README theme
# ------------------------------------------------------------------

def inherit_palette(palette) -> dict:
    p = palette or {}
    bg = norm_hex(p.get("background"), "#0b0b0e")
    stats_theme = p.get("statsTheme") or "radical"
    return {
        "colors": {
            "background": bg,
            "text": norm_hex(p.get("text"), "#e4e4e7"),
            "title": norm_hex(p.get("heading"), "#e9d5ff"),
            "border": norm_hex(p.get("border"), "#3f3f46"),
            "accent": norm_hex(p.get("primary"), "#8b5cf6"),
        },
        "statsTheme": stats_theme_of(stats_theme),
        "streakTheme": streak_theme_of(stats_theme),
        "trophyTheme": trophy_theme_of(stats_theme),
    }


def resolve(component: str, raw_cfg, palette) -> dict:
    cfg = normalize_component(component, raw_cfg)
    inherit = cfg["theme"] == "inherit"
    base = inherit_palette(palette) if inherit else None
    preset = WIDGET_PRESETS.get(cfg["theme"]) or WIDGET_PRESETS["custom"]

    if inherit:
        colors = clone(base["colors"])
    else:
        colors = dict(preset["colors"])
        colors.update(cfg["custom_colors"])

    out = {
        "component": component,
        "mode": "inherit" if inherit else ("custom" if cfg["theme"] == "custom" else "preset"),
        "theme": cfg["theme"],
        "emitColors": not inherit,
        "background": cfg["background"],
        "border": cfg["border"],
        "colors": colors,
        "statsTheme": base["statsTheme"] if inherit else stats_theme_of(preset["stats_theme"]),
        "streakTheme": base["streakTheme"] if inherit else streak_theme_of(preset["streak_theme"]),
        "trophyTheme": base["trophyTheme"] if inherit else trophy_theme_of(preset["trophy_theme"]),
        "accent": colors["accent"],
        "backgroundHex": colors["background"] if cfg["background"] else None,
        "cfg": cfg,
    }

    if component == "stats":
        out["lifetimeCommits"] = cfg["lifetime_commits"]
        out["privateCommits"] = cfg["private_commits"]
        out["hide"] = [row["hide"] for row in WIDGET_STATS_ROWS
                       if (cfg["stats"] or {}).get(row["key"]) is False]
    elif component == "languages":
        layouts = [l for l in WIDGET_LANG_LAYOUTS if l["id"] == cfg["layout"]]
        definition = layouts[0] if layouts else WIDGET_LANG_LAYOUTS[0]
        out["layout"] = definition["layout"]
        out["layoutId"] = definition["id"]
        out["icon"] = icon_of(cfg["icon"])
    elif component == "streak":
        # Nothing extra: arrangement is a layout-editor concern.
        pass
    elif component == "trophies":
        # The colour family is reported on its own ("trophyColor") and never
        # rewrites "trophyTheme": the Theme dropdown stays the single source
        # of truth for the trophy "theme=" parameter.
        matches = [c for c in WIDGET_TROPHY_COLORS if c["id"] == cfg["color"]]
        colour = matches[0] if matches else WIDGET_TROPHY_COLORS[0]
        out["trophyColor"] = colour["id"]
        out["icon"] = icon_of(cfg["icon"])
    elif component == "visitors":
        matches = [c for c in WIDGET_BADGE_COLORS if c["id"] == cfg["color"]]
        colour = matches[0] if matches else WIDGET_BADGE_COLORS[0]
        out["badgeColor"] = colour["color"] or colors["accent"]
        out["style"] = cfg["style"]
    elif component == "extra":
        out["icon"] = icon_of(cfg["icon"])
    return out


# ------------------------------------------------------------------
# URL builders (mirrored from widget-themes.js)
# ------------------------------------------------------------------

_SAFE = "-_.!~*'()"


def _encode(value) -> str:
    return quote(str(value), safe=_SAFE)


def q(pairs) -> str:
    """Deterministic order, only non-empty entries, encodeURIComponent rules."""
    out = []
    for pair in pairs:
        if not pair:
            continue
        key = pair[0]
        value = pair[1] if len(pair) > 1 else None
        if value is None or value == "":
            continue
        out.append(_encode(key) + "=" + _encode(value))
    return "&".join(out)


def stats_url(username: str, r: dict) -> str:
    pairs = [["username", username], ["show_icons", "true"],
             ["theme", r["statsTheme"]]]
    if r["emitColors"]:
        colors = r["colors"]
        pairs += [
            ["title_color", url_hex(colors["title"], "#58a6ff")],
            ["text_color", url_hex(colors["text"], "#c9d1d9")],
            ["icon_color", url_hex(colors["accent"], "#58a6ff")],
            ["border_color", url_hex(colors["border"], "#30363d")],
            ["ring_color", url_hex(colors["accent"], "#58a6ff")],
            ["bg_color", url_hex(colors["background"], "#0d1117")
             if r["background"] else "00000000"],
        ]
        if not r["border"]:
            pairs.append(["hide_border", "true"])
    if r["lifetimeCommits"]:
        pairs.append(["include_all_commits", "true"])
    if r["privateCommits"]:
        pairs.append(["count_private", "true"])
    if r["hide"]:
        pairs.append(["hide", ",".join(r["hide"])])
    # The original host is paused (503); use the maintained drop-in successor.
    return "https://github-stats-extended.vercel.app/api?" + q(pairs)


def languages_url(username: str, r: dict) -> str:
    pairs = [["username", username], ["layout", r["layout"]],
             ["theme", r["statsTheme"]]]
    if r["emitColors"]:
        colors = r["colors"]
        pairs += [
            ["title_color", url_hex(colors["title"], "#58a6ff")],
            ["text_color", url_hex(colors["text"], "#c9d1d9")],
            ["bg_color", url_hex(colors["background"], "#0d1117")
             if r["background"] else "00000000"],
            ["border_color", url_hex(colors["border"], "#30363d")],
        ]
        if not r["border"]:
            pairs.append(["hide_border", "true"])
    if r["icon"] and r["icon"]["emoji"]:
        pairs.append(["custom_title", r["icon"]["emoji"] + " Top Languages"])
    return "https://github-stats-extended.vercel.app/api/top-langs/?" + q(pairs)


def streak_url(username: str, r: dict) -> str:
    pairs = [["user", username], ["theme", r["streakTheme"]]]
    if r["emitColors"]:
        colors = r["colors"]
        pairs += [
            ["background", url_hex(colors["background"], "#0d1117")
             if r["background"] else "transparent"],
            ["border", url_hex(colors["border"], "#30363d")],
            ["ring", url_hex(colors["accent"], "#58a6ff")],
            ["fire", url_hex(colors["accent"], "#58a6ff")],
            ["currStreakNum", url_hex(colors["text"], "#c9d1d9")],
            ["currStreakLabel", url_hex(colors["title"], "#58a6ff")],
            ["sideNums", url_hex(colors["text"], "#c9d1d9")],
            ["sideLabels", url_hex(colors["title"], "#58a6ff")],
            ["dates", url_hex(colors["text"], "#c9d1d9")],
            ["stroke", url_hex(colors["border"], "#30363d")],
        ]
        if not r["border"]:
            pairs.append(["hide_border", "true"])
    return "https://streak-stats.demolab.com/?" + q(pairs)


def trophies_url(username: str, r: dict) -> str:
    # Parameter order matches widget-themes.js exactly: `theme` comes straight
    # from the Theme dropdown, the colour family rides along as `color` so it
    # never overwrites that choice, and the five colour slots are emitted
    # whenever the widget left inherit mode.
    pairs = [["username", username], ["theme", r["trophyTheme"]]]
    if r.get("trophyColor") and r["trophyColor"] != "theme":
        pairs.append(["color", r["trophyColor"]])
    if not r["background"]:
        pairs.append(["no-bg", "true"])
    if not r["border"]:
        pairs.append(["no-frame", "true"])
    if r["emitColors"]:
        colors = r["colors"]
        pairs += [
            ["bg_color", url_hex(colors["background"], "#0d1117")],
            ["text_color", url_hex(colors["text"], "#c9d1d9")],
            ["title_color", url_hex(colors["title"], "#58a6ff")],
            ["border_color", url_hex(colors["border"], "#30363d")],
            ["accent_color", url_hex(colors["accent"], "#58a6ff")],
        ]
    return "https://github-profile-trophy-dun.vercel.app/?" + q(pairs)


def visitors_url(username: str, r: dict) -> str:
    pairs = [["username", username],
             ["color", url_hex(r["badgeColor"], "#8b5cf6")]]
    if r["style"] and r["style"] != "default":
        pairs.append(["style", r["style"]])
    return "https://komarev.com/ghpvc/?" + q(pairs)


def graph_url(username: str, r: dict) -> str:
    colors = r["colors"]
    if r["emitColors"]:
        bg = url_hex(colors["background"], "#0d1117") if r["background"] else "transparent"
        line_color = url_hex(colors["accent"], "#8b5cf6")
        title_color = url_hex(colors["title"], "#e9d5ff")
        point = url_hex(colors["accent"], "#8b5cf6")
        hide_border = "true" if not r["border"] else "false"
    else:
        inherit_graph = r["inheritGraph"]
        bg = inherit_graph["bg"]
        line_color = inherit_graph["color"]
        title_color = inherit_graph["line"]
        point = inherit_graph["point"]
        hide_border = "false"
    pairs = [
        ["username", username],
        ["bg_color", bg],
        ["color", line_color],
        ["line", title_color],
        ["point", point],
        ["area", "true"],
        ["area_color", point],
        ["hide_border", hide_border],
    ]
    return "https://gh-readme-activity-graph.vercel.app/graph?" + q(pairs)


def build(username: str, gh, raw_cfgs, palette) -> dict:
    """Build every widget URL the enabled toggles ask for.

    `gh`      -> github_settings (toggles + stat visibility)
    `palette` -> effective README theme palette (for inherit mode)
    """
    cfgs = normalize(raw_cfgs)
    out = {}

    def flag(name):
        if isinstance(gh, dict):
            return bool(gh.get(name))
        return bool(getattr(gh, name, False))

    r = lambda component: resolve(component, cfgs[component], palette)  # noqa: E731

    if flag("show_stats"):
        out["stats"] = stats_url(username, r("stats"))
    if flag("show_top_languages"):
        out["languages"] = languages_url(username, r("languages"))
    if flag("show_streak"):
        out["streak"] = streak_url(username, r("streak"))
    if flag("show_trophies"):
        out["trophies"] = trophies_url(username, r("trophies"))
    if flag("show_profile_views"):
        out["visitors"] = visitors_url(username, r("visitors"))
    if flag("show_contribution_graph"):
        extra = r("extra")
        extra["inheritGraph"] = {
            "bg": url_hex((palette or {}).get("background"), "#0b0b0e"),
            "color": url_hex((palette or {}).get("primary"), "#8b5cf6"),
            "line": url_hex((palette or {}).get("secondary"), "#22d3ee"),
            "point": url_hex((palette or {}).get("primary"), "#8b5cf6"),
        }
        out["graph"] = graph_url(username, extra)
    return out
