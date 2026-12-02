import json

from urllib.parse import (
    urlparse,
    parse_qs,
    urlencode,
)

from urllib.request import urlopen
from urllib.error import URLError, HTTPError


# Extract a YouTube video identifier
def get_youtube_video_id(url: str):

    try:
        parsed = urlparse(url)
        hostname = parsed.hostname

        if hostname in (
            "youtube.com",
            "www.youtube.com",
            "m.youtube.com",
        ):
            if parsed.path == "/watch":
                return parse_qs(
                    parsed.query
                ).get("v", [None])[0]

            if parsed.path.startswith("/shorts/"):
                return parsed.path.split("/")[2]

        if hostname == "youtu.be":
            return parsed.path.strip("/")

        return None

    except ValueError:
        return None


# Verify a YouTube educational video
def verify_youtube_video(url: str):

    video_id = get_youtube_video_id(url)

    if not video_id:
        return None

    # Validate the video identifier
    allowed_characters = (
        "abcdefghijklmnopqrstuvwxyz"
        "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        "0123456789_-"
    )

    if (
        len(video_id) != 11
        or any(
            character not in allowed_characters
            for character in video_id
        )
    ):
        return None

    # Create a canonical video URL
    canonical_url = (
        "https://www.youtube.com/watch?v="
        + video_id
    )

    # Construct verification request
    parameters = urlencode({
        "url": canonical_url,
        "format": "json",
    })

    verification_url = (
        "https://www.youtube.com/oembed?"
        + parameters
    )

    try:
        with urlopen(
            verification_url,
            timeout=10,
        ) as response:

            metadata = json.loads(
                response.read(65536)
            )

        if metadata.get("type") != "video":
            return None

        if not metadata.get("title"):
            return None

        return {
            "title": metadata["title"],
            "source_name": metadata.get("author_name"),
            "resource_url": canonical_url,
            "thumbnail_url": metadata.get("thumbnail_url"),
            "resource_type": "video",
            "duration_minutes": None,
        }

    except (
        HTTPError,
        URLError,
        TimeoutError,
        ValueError,
    ):
        return None


# Verify discovered video candidates
def verify_video_candidates(sources: list[dict]):

    verified = []
    checked_ids = set()

    for source in sources:

        url = source.get("url")

        if not url:
            continue

        video_id = get_youtube_video_id(url)

        if not video_id:
            continue

        if video_id in checked_ids:
            continue

        checked_ids.add(video_id)

        resource = verify_youtube_video(url)

        if resource:
            verified.append(resource)

    return verified