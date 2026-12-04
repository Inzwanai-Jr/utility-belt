"""Tool registry for the tools hub."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Tool:
    slug: str
    name: str
    description: str
    icon: str = "🧰"
    tags: tuple[str, ...] = ()
    backend_required: bool = False
    enabled: bool = True

    @property
    def url(self) -> str:
        return f"/tools/{self.slug}"


TOOLS: tuple[Tool, ...] = (
    Tool(
        slug="youtube-transcript",
        name="YouTube Transcript",
        description="Paste a video link, get a timestamped transcript for studying.",
        icon="📝",
        tags=("youtube", "study", "text"),
        backend_required=True,
    ),
    Tool(
        slug="youtube-audio",
        name="YouTube Audio",
        description="Extract audio from a video as MP3.",
        icon="🎵",
        tags=("youtube", "audio", "download"),
        backend_required=True,
        enabled=False,  # flip to True when you're comfortable with the ToS surface
    ),
    Tool(
        slug="url-shortener",
        name="URL Shortener",
        description="Shorten long links with custom aliases and click analytics.",
        icon="🔗",
        tags=("links", "sharing"),
    ),
)


def active_tools() -> list[Tool]:
    return [t for t in TOOLS if t.enabled]


def get_tool(slug: str) -> Tool | None:
    return next((t for t in TOOLS if t.slug == slug and t.enabled), None)