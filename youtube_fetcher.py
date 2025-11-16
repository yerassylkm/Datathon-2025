from googleapiclient.discovery import build
from config import YOUTUBE_API_KEY
import re

def extract_video_id(url: str) -> str:
    """
    Extract video ID from a YouTube URL
    """
    regex = r"(?:v=|\/)([0-9A-Za-z_-]{11}).*"
    match = re.search(regex, url)
    if match:
        return match.group(1)
    raise ValueError("Invalid YouTube URL")

def get_comments(video_url: str, max_results: int = 50):
    """
    Fetch comments from a YouTube video
    """
    video_id = extract_video_id(video_url)
    youtube = build("youtube", "v3", developerKey=YOUTUBE_API_KEY)

    comments = []
    request = youtube.commentThreads().list(
        part="snippet",
        videoId=video_id,
        maxResults=max_results,
        textFormat="plainText"
    )
    response = request.execute()

    for item in response.get("items", []):
        comment = item["snippet"]["topLevelComment"]["snippet"]
        comments.append({
            "author": comment.get("authorDisplayName"),
            "text": comment.get("textDisplay"),
            "published_at": comment.get("publishedAt"),
            "like_count": comment.get("likeCount")
        })

    return comments
