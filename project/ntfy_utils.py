import requests
from config import NTFY_SERVER, NTFY_TOPIC, NTFY_PRIORITY

def send_ntfy_notification(title, message, priority=None):
    """
    Send a notification to ntfy topic
    """
    if priority is None:
        priority = NTFY_PRIORITY

    try:
        url = f"{NTFY_SERVER}/{NTFY_TOPIC}"
        safe_title = title.encode("ascii", errors="ignore").decode("ascii").strip()
        if not safe_title:
            safe_title = "Attendance Alert"

        headers = {
            "Title": safe_title,
            "Priority": priority,
            "Tags": "face,attendance",
            "Content-Type": "text/plain; charset=utf-8"
        }

        response = requests.post(url, data=message.encode("utf-8"), headers=headers)
        response.raise_for_status()

        print(f"NTFY notification sent: {safe_title}")

    except Exception as e:
        print(f"NTFY notification error: {e}")

def send_attendance_notification(person_name, attendance_type, timestamp=None):
    """
    Send attendance notification to ntfy
    """
    if timestamp is None:
        import time
        timestamp = time.strftime('%H:%M:%S')

    title = f"📱 {person_name} - {attendance_type}"
    message = f"{person_name} marked {attendance_type.lower()} at {timestamp}"

    send_ntfy_notification(title, message)