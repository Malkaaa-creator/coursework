import face_recognition
import cv2
import os
import numpy as np

def load_known_faces(known_faces_dir):
    known_encodings = []
    known_names = []

    if not os.path.exists(known_faces_dir):
        os.makedirs(known_faces_dir)
        print(f"Создана папка: {known_faces_dir}. Добавьте туда фото.")
        return [], []

    for filename in os.listdir(known_faces_dir):
        if filename.lower().endswith((".jpg", ".png", ".jpeg")):
            path = os.path.join(known_faces_dir, filename)
            image = face_recognition.load_image_file(path)
            encodings = face_recognition.face_encodings(image)

            if len(encodings) > 0:
                known_encodings.append(encodings[0])
                known_names.append(os.path.splitext(filename)[0])
                print(f"Загружено лицо: {filename}")
            else:
                print(f"Внимание: на фото {filename} не найдено лицо.")

    return known_encodings, known_names

def recognize_faces_in_frame(frame, known_encodings, known_names):
    # Сжимаем кадр в 4 раза для производительности
    small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
    rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)

    face_locations = face_recognition.face_locations(rgb_small_frame)
    face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)

    face_names = []
    for face_encoding in face_encodings:
        matches = face_recognition.compare_faces(known_encodings, face_encoding, tolerance=0.5)
        name = "Unknown"

        face_distances = face_recognition.face_distance(known_encodings, face_encoding)
        if len(face_distances) > 0:
            best_match_index = np.argmin(face_distances)
            if matches[best_match_index]:
                name = known_names[best_match_index]

        face_names.append(name)

    return face_locations, face_names
