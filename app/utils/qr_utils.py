import qrcode
import os
import json

QR_DIR = "static/qr"
os.makedirs(QR_DIR, exist_ok=True)

def generate_qr(student_id: str) -> str:
    qr_path = os.path.join(QR_DIR, f"{student_id}.png")
    payload = json.dumps({"sid": student_id})
    img = qrcode.make(payload)
    img.save(qr_path)
    return qr_path
