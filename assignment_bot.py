from __future__ import annotations
import os
from datetime import datetime, timedelta, timezone

from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

SCOPES = ["https://www.googleapis.com/auth/calendar.readonly"]

def get_service():
    creds = None
    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            from google.auth.transport.requests import Request
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file("credentials.json", SCOPES)
            # Opens a browser for sign-in; keeps token in token.json
            creds = flow.run_local_server(port=0, prompt="consent")
        with open("token.json", "w") as f:
            f.write(creds.to_json())

    return build("calendar", "v3", credentials=creds)

def main():
    service = get_service()

    now = datetime.now(timezone.utc)
    time_min = now.isoformat()
    time_max = (now + timedelta(days=7)).isoformat()  # look ahead 7 days

    result = service.events().list(
        calendarId="primary",      # or a specific calendar ID
        timeMin=time_min,
        timeMax=time_max,
        singleEvents=True,         # expands recurring events
        orderBy="startTime",
        maxResults=10,
    ).execute()

    events = result.get("items", [])
    if not events:
        print("No upcoming events found.")
        return

    for ev in events:
        start = ev.get("start", {})
        start_iso = start.get("dateTime") or start.get("date")  # all-day events use 'date'
        print(f"{ev.get('summary', '(No title)')} — {start_iso}")

if __name__ == "__main__":
    main()