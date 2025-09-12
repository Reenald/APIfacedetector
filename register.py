from flask import Blueprint, request, jsonify
import os
import face_recognition

register_bp = Blueprint('register', __name__)

REGISTERED_FOLDER = 'registered_faces'
os.makedirs(REGISTERED_FOLDER, exist_ok=True)

def get_face_encoding(image_path):
    img = face_recognition.load_image_file(image_path)
    encodings = face_recognition.face_encodings(img)
    return encodings[0] if len(encodings) > 0 else None

@register_bp.route('/register', methods=['POST'])
def register_face():
    if 'image' not in request.files or 'username' not in request.form:
        return jsonify({'error': 'Username dan image harus disertakan'}), 400

    file = request.files['image']
    username = request.form['username']

    if file.filename == '':
        return jsonify({'error': 'File tidak valid'}), 400

    save_path = os.path.join(REGISTERED_FOLDER, f"{username}.jpg")
    file.save(save_path)

    new_encoding = get_face_encoding(save_path)
    if new_encoding is None:
        os.remove(save_path)
        return jsonify({'status': 'failure', 'message': 'Wajah tidak terdeteksi'}), 400

    # cek duplikat
    for existing_file in os.listdir(REGISTERED_FOLDER):
        existing_path = os.path.join(REGISTERED_FOLDER, existing_file)
        if existing_path == save_path:
            continue

        existing_encoding = get_face_encoding(existing_path)
        if existing_encoding is not None:
            match = face_recognition.compare_faces([existing_encoding], new_encoding)[0]
            if match:
                os.remove(save_path)
                return jsonify({'status': 'failure', 'message': 'Wajah sudah pernah diregistrasi'}), 400

    return jsonify({'status': 'success', 'message': f'Wajah {username} berhasil diregistrasi.'}), 200
