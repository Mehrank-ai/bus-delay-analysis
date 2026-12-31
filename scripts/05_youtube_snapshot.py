"""Step 7.7. Dated snapshot of a YouTube channel: videos, statistics, comments.

Set the key in the terminal, never in this file:
  export YOUTUBE_API_KEY=...        (Windows: set YOUTUBE_API_KEY=...)
  python scripts/05_youtube_snapshot.py @ChannelHandle
"""
import datetime
import os
import pathlib
import sys

import pandas as pd
import requests
from textblob import TextBlob

KEY = os.environ.get("YOUTUBE_API_KEY") or sys.exit("Set YOUTUBE_API_KEY first.")
HANDLE = sys.argv[1] if len(sys.argv) > 1 else sys.exit("Give a channel handle, such as @ChannelHandle")
API = "https://www.googleapis.com/youtube/v3/"
OUT = pathlib.Path(__file__).resolve().parents[1] / "data" / "youtube"
OUT.mkdir(parents=True, exist_ok=True)
today = datetime.date.today().isoformat()


def get(path, **params):
    return requests.get(API + path, params={**params, "key": KEY}, timeout=60)


r = get("channels", part="snippet,statistics,contentDetails", forHandle=HANDLE)
if r.status_code != 200 or not r.json().get("items"):
    sys.exit(f"Channel not found (status {r.status_code}).")
ch = r.json()["items"][0]
print(ch["snippet"]["title"], ch["statistics"])
uploads = ch["contentDetails"]["relatedPlaylists"]["uploads"]
items = get("playlistItems", part="contentDetails", playlistId=uploads, maxResults=20).json()["items"]
ids = [i["contentDetails"]["videoId"] for i in items]
videos = get("videos", part="snippet,statistics", id=",".join(ids)).json()["items"]
pd.DataFrame([{"snapshot": today, "video_id": v["id"], "link": f"https://www.youtube.com/watch?v={v['id']}",
               "title": v["snippet"]["title"], "published": v["snippet"]["publishedAt"],
               "views": v["statistics"].get("viewCount"), "likes": v["statistics"].get("likeCount"),
               "comments": v["statistics"].get("commentCount")} for v in videos]).to_csv(OUT / f"videos_{today}.csv", index=False)
rows = []
for vid in ids:
    r = get("commentThreads", part="snippet", videoId=vid, maxResults=50, textFormat="plainText")
    if r.status_code != 200:
        print("Skipped", vid, "status", r.status_code, "(comments may be off)")
        continue
    for c in r.json().get("items", []):
        s = c["snippet"]["topLevelComment"]["snippet"]      # the author's name is not saved
        b = TextBlob(s["textDisplay"]).sentiment
        rows.append({"snapshot": today, "video_id": vid, "published": s["publishedAt"], "comment": s["textDisplay"],
                     "polarity": round(b.polarity, 3), "subjectivity": round(b.subjectivity, 3)})
pd.DataFrame(rows).to_csv(OUT / f"comments_{today}.csv", index=False)
print("Saved", len(videos), "videos and", len(rows), "comments for", today)
