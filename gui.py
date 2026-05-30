import tkinter as tk
import customtkinter as ctk
import cv2
from PIL import Image
import face_engine
import database
import exporter
from datetime import datetime

# Настройки темы
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class AttendanceApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.last_seen_times = {}
        self.title("Face Recognition Attendance System")
        self.geometry("1100x600")

        # Инициализация
        database.init_db()
        self.known_encodings, self.known_names = face_engine.load_known_faces("known_faces")

        # Настройка сетки
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # ЛЕВАЯ ПАНЕЛЬ
        self.sidebar = ctk.CTkFrame(self, width=250, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")

        self.logo_label = ctk.CTkLabel(self.sidebar, text="FACE CONTROL", font=ctk.CTkFont(size=20, weight="bold"))
        self.logo_label.pack(pady=20)

        self.btn_export = ctk.CTkButton(self.sidebar, text="Выгрузить в Excel", command=self.run_export)
        self.btn_export.pack(pady=10, padx=20)

        self.log_textbox = ctk.CTkTextbox(self.sidebar, width=220, height=350)
        self.log_textbox.pack(pady=10, padx=10)
        self.log_textbox.insert("0.0", "Лог событий:\n" + "-" * 20)

        # ЦЕНТРАЛЬНАЯ ПАНЕЛЬ (Видео)
        self.video_frame = ctk.CTkFrame(self)
        self.video_frame.grid(row=0, column=1, padx=20, pady=20, sticky="nsew")

        self.video_label = ctk.CTkLabel(self.video_frame, text="")
        self.video_label.pack(expand=True, fill="both")

        self.cap = cv2.VideoCapture(0)
        self.update_frame()



    def update_frame(self):
        ret, frame = self.cap.read()
        if ret:
            # Распознавание
            face_locations, face_names = face_engine.recognize_faces_in_frame(frame, self.known_encodings,
                                                                              self.known_names)

            for (top, right, bottom, left), name in zip(face_locations, face_names):
                top, right, bottom, left = top * 4, right * 4, bottom * 4, left * 4

                color = (0, 255, 0) if name != "Unknown" else (0, 0, 255)
                cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
                cv2.putText(frame, name, (left, bottom + 25), cv2.FONT_HERSHEY_DUPLEX, 0.7, color, 1)

                if name != "Unknown":
                    database.log_attendance(name)
                    self.add_to_log(name)  # Передаем только имя, время добавится внутри

            # Конвертация для GUI без Warning
            cv_img = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(cv_img)
            ctk_img = ctk.CTkImage(light_image=img, dark_image=img, size=(640, 480))

            self.video_label.configure(image=ctk_img)
            self.video_label.image = ctk_img

        self.after(10, self.update_frame)

    def add_to_log(self, name):
        now = datetime.now()

        # Проверяем, когда мы видели этого человека последний раз в графическом логе
        if name in self.last_seen_times:
            last_time = self.last_seen_times[name]
            # Если прошло меньше 5 минут (300 секунд), ничего не пишем в GUI
            if (now - last_time).total_seconds() < 300:
                return

        # Если прошло > 5 минут или человек новый — пишем в лог
        self.last_seen_times[name] = now
        current_time = now.strftime("%H:%M:%S")

        log_message = f"[{current_time}] Узнан: {name}"
        self.log_textbox.insert("end", f"\n{log_message}")
        self.log_textbox.see("end")

    def run_export(self):
        exporter.export_to_excel()
        self.add_to_log(">>> ОТЧЕТ СОЗДАН")

    def on_closing(self):
        self.cap.release()
        self.destroy()

if __name__ == "__main__":
    app = AttendanceApp()
    app.protocol("WM_DELETE_WINDOW", app.on_closing)
    app.mainloop()
