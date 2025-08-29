from flask import Flask, request, jsonify
import cv2
import os

app = Flask(__name__)

# Memuat classifier wajah bawaan dari OpenCV
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

# Direktori untuk menyimpan sementara file yang diunggah
UPLOAD_FOLDER = 'uploads'
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Fungsi untuk mendeteksi wajah
def detect_face_in_file(image_path):
    img = cv2.imread(image_path)
    if img is None:
        return  

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, 1.1, 4)

    return len(faces) > 0

# Variabel untuk menghitung jumlah wajah yang terdeteksi
face_count = 0

@app.route('/detect_and_count', methods=['POST'])
def detect_and_count_faces():
    global face_count

    # Memeriksa apakah file ada dalam permintaan
    if 'image' not in request.files:
        return jsonify({'error': 'No image file provided'}), 400

    file = request.files['image']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400

    # Simpan file yang diunggah
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
    file.save(filepath)

    # Lakukan deteksi wajah
    has_face = detect_face_in_file(filepath)

    # Hapus file setelah digunakan
    os.remove(filepath)

    # Jika wajah terdeteksi, tambahkan hitungan dan kirim respons yang sesuai
    if has_face:
        face_count += 1
        return jsonify({
            'status': 'success',
            'message': 'Wajah terdeteksi.',
            'total_faces_detected': face_count
        }), 200
    else:
        # Jika tidak ada wajah, kirim respons false
        return jsonify({
            'status': 'failure',
            'message': 'Wajah tidak terdeteksi.'
        }), 200

@app.route('/tes', methods=['GET'])
def tes():
    return jsonify({'message': 'Ini adalah endpoint tes.'})

if __name__ == '__main__': 
    app.run(debug=True, port=5001)
