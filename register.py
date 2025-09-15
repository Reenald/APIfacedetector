import os
import json
from flask import Blueprint, request, jsonify
import face_recognition
from werkzeug.utils import secure_filename
import numpy as np

register_bp = Blueprint("register", __name__)

UPLOAD_FOLDER = "uploads"
REGISTERED_FOLDER = "registered_faces"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(REGISTERED_FOLDER, exist_ok=True)

DB_FILE = "faces_db.json"


# ===== Fungsi bantu =====
def load_db():
    if os.path.exists(DB_FILE):
        with open(DB_FILE, "r") as f:
            data = json.load(f)
            # ubah list ke numpy array
            return {k: np.array(v) for k, v in data.items()}
    return {}


def save_db(db):
    with open(DB_FILE, "w") as f:
        # ubah numpy array ke list biar bisa di-JSON
        json.dump({k: v.tolist() for k, v in db.items()}, f)


# load database awal
registered_faces = load_db()


# ===== Endpoint Register =====
@register_bp.route("/register", methods=["POST"])
def register():
    if "file" not in request.files:
        return jsonify({"status": "error", "message": "File harus disertakan"}), 400

    file = request.files["file"]
    username = request.form.get("username")

    if not username:
        return jsonify({"status": "error", "message": "Username wajib diisi"}), 400

    # Simpan sementara ke uploads/
    filename = secure_filename(file.filename)
    filepath = os.path.join(UPLOAD_FOLDER, filename)
    file.save(filepath)

    # Load gambar
    img = face_recognition.load_image_file(filepath)
    face_locations = face_recognition.face_locations(img)
    face_encodings = face_recognition.face_encodings(img, face_locations)

    if len(face_encodings) == 0:
        return jsonify({"status": "error", "message": "Tidak ada wajah terdeteksi"}), 400
    if len(face_encodings) > 1:
        return jsonify({"status": "error", "message": "Hanya boleh satu wajah"}), 400

    new_face_encoding = face_encodings[0]

    # Cek duplikat wajah
    for name, encoding in registered_faces.items():
        match = face_recognition.compare_faces([encoding], new_face_encoding, tolerance=0.5)
        if match[0]:
            return jsonify({"status": "failed", "message": f"Wajah sudah terdaftar sebagai {name}"}), 400

    # Simpan encoding ke database
    registered_faces[username] = new_face_encoding
    save_db(registered_faces)

    # Simpan salinan foto ke folder registered_faces dengan nama username
    new_filename = f"{username}.jpg"
    new_filepath = os.path.join(REGISTERED_FOLDER, new_filename)
    file.save(new_filepath)

    return jsonify({"status": "success", "message": f"Wajah {username} berhasil diregister"})