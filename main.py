import cv2
import face_engine
import database

def main():
    # Инициализация
    database.init_db()
    print("Загрузка базы лиц...")
    known_encodings, known_names = face_engine.load_known_faces("known_faces")

    if not known_encodings:
        print("Критическая ошибка: Нет лиц для распознавания. Добавьте фото в 'known_faces'.")
        return

    video_capture = cv2.VideoCapture(0)
    print("Система запущена. Нажмите 'q' для выхода.")

    while True:
        ret, frame = video_capture.read()
        if not ret:
            break

        # Распознавание
        face_locations, face_names = face_engine.recognize_faces_in_frame(frame, known_encodings, known_names)

        # Отрисовка
        for (top, right, bottom, left), name in zip(face_locations, face_names):
            # Возвращаем координаты к масштабу 1:1
            top, right, bottom, left = top * 4, right * 4, bottom * 4, left * 4

            color = (0, 255, 0) if name != "Unknown" else (0, 0, 255) # зеленый если распознано и красный если неизвестное
            cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
            cv2.rectangle(frame, (left, bottom - 35), (right, bottom), color, cv2.FILLED)
            cv2.putText(frame, name, (left + 6, bottom - 6), cv2.FONT_HERSHEY_DUPLEX, 0.7, (255, 255, 255), 1)

            # Логирование в базу
            if name != "Unknown":
                database.log_attendance(name)

        cv2.imshow('Face Recognition System', frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    video_capture.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
