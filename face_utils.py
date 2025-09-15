import face_recognition

def verify_faces(file1, file2):
    try:
        img1 = face_recognition.load_image_file(file1)
        img2 = face_recognition.load_image_file(file2)

        enc1 = face_recognition.face_encodings(img1)
        enc2 = face_recognition.face_encodings(img2)

        if len(enc1) == 0 or len(enc2) == 0:
            return {"error": "No face detected in one or both images"}

        match = face_recognition.compare_faces([enc1[0]], enc2[0])[0]
        return {"match": bool(match)}

    except Exception as e:
        return {"error": str(e)}


def detect_faces(file):
    try:
        img = face_recognition.load_image_file(file)
        locations = face_recognition.face_locations(img)

        return {
            "faces_detected": len(locations),
            "locations": locations
        }

    except Exception as e:
        return {"error": str(e)}
