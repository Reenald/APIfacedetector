from flask import Blueprint, request, jsonify
import os
import face_recognition

verify_bp = Blueprint('verify', __name__)

REGISTERED_FOLDER = 'registered_faces'
VERIFY_FOLDER = 'verify_faces'
os.makedirs(VERIFY_FOLDER, exist_ok=True)

def get_face_encoding(image_path):
    img = face_recognition.load_image_file(image_path)
    encodings = face_recognition.face_encodings(img)
    return encodings[0] if len(encodings) > 0 else None

@verify_bp.route('/verify', methods=['POST'])
def verify_face():
    if 'image' not in request.files:
        return jsonify({'error': 'Image harus disertakan'}), 400

    file = request.files['image']
    if file.filename == '':
        return jsonify({'error': 'File tidak valid'}), 400

    temp_path = os.path.join(VERIFY_FOLDER, file.filename)
    file.save(temp_path)

    encoding = get_face_encoding(temp_path)
    if encoding is None:
        os.remove(temp_path)
        return jsonify({'status': 'failure', 'message': 'Wajah tidak terdeteksi'}), 400

    for reg_file in os.listdir(REGISTERED_FOLDER):
        reg_path = os.path.join(REGISTERED_FOLDER, reg_file)
        reg_encoding = get_face_encoding(reg_path)
        if reg_encoding is not None:
            match = face_recognition.compare_faces([reg_encoding], encoding)[0]
            if match:
                os.remove(temp_path)
                return jsonify({'status': 'success', 'message': f'Wajah cocok dengan'}), 200

    os.remove(temp_path)
    return jsonify({'status': 'failure', 'message': 'Tidak ada wajah yang cocok'}), 400