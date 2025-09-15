import os
from flask import Blueprint, request, jsonify
import face_recognition
from werkzeug.utils import secure_filename

detect_bp = Blueprint("detect", __name__)

UPLOAD_FOLDER = "detect_faces"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


@detect_bp.route("/detect", methods=["POST"])
def detect_faces():
    if "image" not in request.files:
        return jsonify({"error": "Image harus disertakan"}), 400

    file = request.files["image"]

    if file.filename == "":
        return jsonify({"error": "File tidak valid"}), 400

    filename = secure_filename(file.filename)
    path = os.path.join(UPLOAD_FOLDER, filename)
    file.save(path)

    try:
        img = face_recognition.load_image_file(path)
        locations = face_recognition.face_locations(img)

        if len(locations) == 0:
            return jsonify({
                "status": "no face detected",
                "faces_detected": 0,
                "locations": []
            }), 200

        return jsonify({
            "status": "success",
            "faces_detected": len(locations),
            "locations": locations
        }), 200

    except Exception as e:
        return jsonify({"status": "failure", "error": str(e)}), 500