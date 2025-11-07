from datetime import datetime

def parse_date(s):
    try:
        return datetime.fromisoformat(s)
    except Exception:
        return None
