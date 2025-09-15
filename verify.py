import os
from flask import Blueprint, request, jsonify
import face_recognition
from werkzeug.utils import secure_filename

verify_bp = Blueprint("verify", __name__)

REGISTERED_FOLDER = "registered_faces"
VERIFY_FOLDER = "verify_faces"

# pastiin folder ada
os.makedirs(REGISTERED_FOLDER, exist_ok=True)
os.makedirs(VERIFY_FOLDER, exist_ok=True)


def get_face_encoding(image_path):
    """Helper untuk ambil encoding wajah dari gambar"""
    img = face_recognition.load_image_file(image_path)
    encodings = face_recognition.face_encodings(img)
    return encodings[0] if len(encodings) > 0 else None


@verify_bp.route("/verify", methods=["POST"])
def verify_face():
    if "image" not in request.files or "username" not in request.form:
        return jsonify({"error": "Username dan image harus disertakan"}), 400

    file = request.files["image"]
    username = request.form["username"]

    if file.filename == "":
        return jsonify({"error": "File tidak valid"}), 400

    # path master wajah
    master_path = os.path.join(REGISTERED_FOLDER, f"{username}.jpg")
    if not os.path.exists(master_path):
        return jsonify({"status": "failure", "message": "Wajah belum diregistrasi"}), 404

    # simpan sementara upload verify
    filename = secure_filename(file.filename)
    temp_path = os.path.join(VERIFY_FOLDER, f"temp_{filename}")
    file.save(temp_path)

    # ambil encoding wajah
    master_enc = get_face_encoding(master_path)
    verify_enc = get_face_encoding(temp_path)

    if master_enc is None or verify_enc is None:
        os.remove(temp_path)
        return jsonify({"status": "failure", "message": "Wajah tidak terdeteksi"}), 400

    # bandingkan wajah
    match = face_recognition.compare_faces([master_enc], verify_enc)[0]

    if match:
        # kalau cocok, rename & simpan ke verify_faces
        final_path = os.path.join(VERIFY_FOLDER, f"{username}_verified.jpg")
        os.replace(temp_path, final_path)  # pindahin file
        return jsonify({
            "status": "success",
            "message": f"Wajah cocok dengan {username}",
            "match": True,
            "saved_to": final_path
        }), 200
    else:
        os.remove(temp_path)
        return jsonify({
            "status": "failure",
            "message": f"Wajah tidak cocok dengan {username}",
            "match": False
        }), 400