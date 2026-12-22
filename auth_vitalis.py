"""One-time YouTube OAuth authorization for Vitalis Lab (@VitalisLabHQ) on Google Cloud Project 2."""

from pathlib import Path
from google_auth_oauthlib.flow import InstalledAppFlow

ROOT = Path(__file__).resolve().parent
TOKEN_FILE = ROOT / "brain" / "youtube_token.json"
DL_DIR = Path(r"C:\Users\PABLO\Downloads")
CS_FILES = sorted(DL_DIR.glob("client_secret_193376547753*.json"), key=lambda p: p.stat().st_mtime, reverse=True)
CLIENT_SECRETS = CS_FILES[0] if CS_FILES else Path(r"C:\Users\PABLO\Desktop\CANALYOUTUBE\KidStoryBot\client_secrets.json")

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.readonly",
    "https://www.googleapis.com/auth/yt-analytics.readonly",
]

if __name__ == "__main__":
    TOKEN_FILE.parent.mkdir(parents=True, exist_ok=True)
    flow = InstalledAppFlow.from_client_secrets_file(str(CLIENT_SECRETS), SCOPES)
    creds = flow.run_local_server(port=0, prompt="consent", access_type="offline")
    TOKEN_FILE.write_text(creds.to_json(), encoding="utf-8")
    print(f"TOKEN_SAVED_OK: {TOKEN_FILE}")
