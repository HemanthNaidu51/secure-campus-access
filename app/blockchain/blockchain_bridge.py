def log_access_event(student_id: str, time: str, security_id: str):
    print(f"[Blockchain] Logged: {student_id} at {time} by {security_id}")
    return {"status": "logged"}
