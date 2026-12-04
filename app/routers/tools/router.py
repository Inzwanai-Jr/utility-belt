"""Tools hub router."""

import re
from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import HTMLResponse
from jinja2 import TemplateNotFound
from pydantic import BaseModel, HttpUrl
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import TranscriptsDisabled, NoTranscriptFound, VideoUnavailable

from app.templating import templates
from .registry import active_tools, get_tool

router = APIRouter(prefix="/tools", tags=["tools"])

# YouTube transcript request/response models
class YouTubeTranscriptRequest(BaseModel):
    url: HttpUrl

class TranscriptSegment(BaseModel):
    start: float
    duration: float
    text: str

class YouTubeTranscriptResponse(BaseModel):
    video_id: str
    segments: list[TranscriptSegment]

def extract_video_id(url: str) -> str | None:
    """Extract YouTube video ID from various URL formats."""
    patterns = [
        r'(?:youtube\.com/watch\?v=|youtu\.be/|youtube\.com/embed/|youtube\.com/v/)([a-zA-Z0-9_-]{11})',
        r'youtube\.com/watch\?.*v=([a-zA-Z0-9_-]{11})',
    ]
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None


@router.get("", response_class=HTMLResponse)
async def hub(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="tools/hub.html",
        context={"tools": active_tools(), "page_title": "Tools"},
    )


@router.get("/{slug}", response_class=HTMLResponse)
async def tool_page(slug: str, request: Request):
    tool = get_tool(slug)
    if tool is None:
        raise HTTPException(404)
    template = f"tools/{slug.replace('-', '_')}.html"
    try:
        return templates.TemplateResponse(
            request=request, name=template, context={"tool": tool}
        )
    except TemplateNotFound:
        raise HTTPException(404, "Tool page not found")


@router.post("/youtube-transcript/api", response_model=YouTubeTranscriptResponse)
async def youtube_transcript_api(request: YouTubeTranscriptRequest):
    """Fetch YouTube transcript for a given video URL."""
    url = str(request.url)
    video_id = extract_video_id(url)

    if not video_id:
        raise HTTPException(400, "Invalid YouTube URL format")

    try:
        api = YouTubeTranscriptApi()
        fetched = api.fetch(video_id, languages=['en'])

        segments = [
            TranscriptSegment(
                start=snippet.start,
                duration=snippet.duration,
                text=snippet.text
            )
            for snippet in fetched.snippets
        ]

        return YouTubeTranscriptResponse(video_id=video_id, segments=segments)

    except TranscriptsDisabled:
        raise HTTPException(404, "Transcripts are disabled for this video")
    except NoTranscriptFound:
        raise HTTPException(404, "No transcript found for this video")
    except VideoUnavailable:
        raise HTTPException(404, "Video is unavailable")
    except Exception as e:
        raise HTTPException(500, f"Failed to fetch transcript: {str(e)}")