
# live.py

import cv2
import time
import threading
import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
from recognition import recognize
from models import mark_attendance_db, get_person
from email_utils import send_email
from models import get_person_with_email
from ntfy_utils import send_attendance_notification


class LiveSystem:

    def __init__(self, face_engine, camera_index=0):
        self.face_engine = face_engine
        self.cap, self.actual_camera_index = self._open_camera(camera_index)

        if not self.cap or not self.cap.isOpened():
            messagebox.showerror(
                "Camera error",
                "Unable to open camera. Check DroidCam is running and the correct camera index is selected."
            )
            return

        self.running = True
        self.frame = None
        self.annotated_frame = None
        self.lock = threading.Lock()
        self.processing = False
        self.last_alert = ""
        self.face_boxes = []
        self.popup_window = None
        self.email_sent_cache = set()

        # Create window with improved styling
        self.window = tk.Toplevel()
        self.window.title("Live Attendance System")
        self.window.geometry("1000x750")
        self.window.configure(bg="#f0f0f0")
        self.window.protocol("WM_DELETE_WINDOW", self.stop)

        # Header frame
        header_frame = tk.Frame(self.window, bg="#2c3e50", height=80)
        header_frame.pack(fill="x", pady=(0, 10))
        
        title_label = tk.Label(
            header_frame, 
            text="🎥 Live Attendance Tracking", 
            font=("Segoe UI", 20, "bold"),
            fg="white",
            bg="#2c3e50",
            pady=15
        )
        title_label.pack()

        # Status frame with better styling
        status_frame = tk.Frame(self.window, bg="#ecf0f1", relief="ridge", bd=2)
        status_frame.pack(fill="x", padx=20, pady=(0, 10))
        
        self.status_label = tk.Label(
            status_frame,
            text="🟢 System Ready - Waiting for faces...",
            font=("Segoe UI", 13),
            fg="#27ae60",
            bg="#ecf0f1",
            pady=12
        )
        self.status_label.pack()

        # Video frame with border
        video_frame = tk.Frame(self.window, bg="#34495e", relief="solid", bd=3)
        video_frame.pack(padx=20, pady=10)
        
        self.label = tk.Label(video_frame, bg="#2c3e50")
        self.label.pack(padx=5, pady=5)

        if self.actual_camera_index != camera_index:
            self.set_status(f"📹 Using camera index {self.actual_camera_index}", "#3498db")

        threading.Thread(target=self.capture_loop, daemon=True).start()
        threading.Thread(target=self.detect_loop, daemon=True).start()
        self.window.after(30, self.update_preview)

    def _open_camera(self, camera_index):

        # ---------- 1. Try normal webcam (works for laptop + USB DroidCam) ----------
        backends = [cv2.CAP_DSHOW, cv2.CAP_MSMF, cv2.CAP_ANY]

        for backend in backends:
            try:
                cap = cv2.VideoCapture(camera_index, backend)
                if cap.isOpened():
                    return cap, camera_index
                cap.release()
            except:
                pass


        # ---------- 2. Try DroidCam IP (WiFi mode) ----------
        # CHANGE THIS IP ACCORDING TO YOUR PHONE
        droidcam_urls = [
            "http://127.0.0.1:4747/video",     # USB mode
            "http://192.168.1.10:4747/video", # WiFi (change this)
            "http://192.168.1.2:4747/video"
        ]

        for url in droidcam_urls:
            try:
                cap = cv2.VideoCapture(url)
                if cap.isOpened():
                    return cap, url
            except:
                pass


        # ---------- 3. fallback scan ----------
        for idx in range(0, 5):
            try:
                cap = cv2.VideoCapture(idx)
                if cap.isOpened():
                    return cap, idx
                cap.release()
            except:
                pass

        return None, None

    def capture_loop(self):
        while self.running:
            ret, frm = self.cap.read()
            if not ret:
                time.sleep(0.02)
                continue

            with self.lock:
                self.frame = frm
            time.sleep(0.01)

    def detect_loop(self):
        while self.running:
            if self.processing:
                time.sleep(0.02)
                continue

            with self.lock:
                if self.frame is None:
                    continue
                frame = self.frame.copy()

            # Rotate frame 90 degrees clockwise for vertical phone orientation
            frame = cv2.rotate(frame, cv2.ROTATE_90_COUNTERCLOCKWISE)
            
            self.processing = True
            faces = self.face_engine.detect(frame)
            

            any_label = False

            for f in faces:
                emb = f.normed_embedding
                ptype, pid, score = recognize(emb)
                if pid:
                    # person_data = get_person(ptype, pid)
                    person_data = get_person_with_email(ptype, pid)

                    if person_data is None:
                        # Person was deleted but embedding remains
                        label = "Deleted Person"
                    else:
                        #name, code = person_data
                        name, code, email = person_data
                        msg, remaining_time = mark_attendance_db(ptype, pid)
                        label = f"{name} ({code}) ({score:.2f})"
                        if msg == "Entry":
                            self.set_status(f"✅ {name}: Entry marked successfully!", "#27ae60")
                            label += " [Entry]"
                            any_label = True
                            self.show_popup(f"Entry Marked", f"Welcome {name}!\nEntry time recorded.", "#27ae60")

                            # Send NTFY notification
                            send_attendance_notification(name, "Entry")

                            key = f"{ptype}_{pid}_Entry"

                            if email and key not in self.email_sent_cache:
                                send_email(
                                    email,
                                    "Attendance Entry",
                                    f"Hi {name},\n\nYour entry has been marked at {time.strftime('%H:%M:%S')}.\n\nBest regards,\nAttendance System"
                                )
                                self.email_sent_cache.add(key)



                        elif msg == "Exit":
                            self.set_status(f"🚪 {name}: Exit marked successfully!", "#e67e22")
                            label += " [Exit]"
                            any_label = True
                            self.show_popup(f"Exit Marked", f"Goodbye {name}!\nExit time recorded.", "#e67e22")
                            
                            # Send NTFY notification
                            send_attendance_notification(name, "Exit")

                            key = f"{ptype}_{pid}_Exit"

                            if email and key not in self.email_sent_cache:
                                send_email(
                                    email,
                                    "Attendance Exit",
                                    f"Hi {name},\n\nYour exit has been marked at {time.strftime('%H:%M:%S')}.\n\nGoodbye!\nAttendance System"
                                )
                                self.email_sent_cache.add(key)


                            
                        elif msg == "Exit too soon":
                            # Format remaining time
                            minutes = int(remaining_time.total_seconds() // 60)
                            seconds = int(remaining_time.total_seconds() % 60)
                            time_str = f"{minutes} min {seconds} sec" if minutes > 0 else f"{seconds} sec"
                            
                            self.set_status(f"⏳ {name}: Can exit after {time_str}", "#e74c3c")
                            label += " [Too soon]"
                            any_label = True
                            # self.show_popup(
                            #     f"Exit Too Soon", 
                            #     f"{name}, please wait!\nYou can exit after: {time_str}",
                            #     "#e74c3c"
                            # )
                else:
                    label = "Unknown"
                self.face_engine.draw_bbox_with_label(frame, f.bbox, label)

            if not any_label:
                self.set_status("🟢 System Active - Scanning for faces...", "#3498db")

            with self.lock:
                self.annotated_frame = frame
            
            self.processing = False
            time.sleep(0.03)

    def set_status(self, text, color="#3498db"):
        if text == self.last_alert:
            return
        self.last_alert = text
        self.status_label.config(text=text, fg=color)

    def show_popup(self, title, message, color):
        """Show a beautiful popup that auto-closes after 3 seconds"""
        # Close existing popup if any
        if self.popup_window is not None:
            try:
                self.popup_window.destroy()
            except:
                pass
        
        # Create new popup
        self.popup_window = tk.Toplevel(self.window)
        self.popup_window.title(title)
        self.popup_window.geometry("400x180")
        self.popup_window.resizable(False, False)
        self.popup_window.configure(bg="white")
        
        # Center the popup on screen
        self.popup_window.update_idletasks()
        x = (self.popup_window.winfo_screenwidth() // 2) - (400 // 2)
        y = (self.popup_window.winfo_screenheight() // 2) - (180 // 2)
        self.popup_window.geometry(f"400x180+{x}+{y}")
        
        # Make it stay on top
        self.popup_window.attributes('-topmost', True)
        
        # Header with color
        header_frame = tk.Frame(self.popup_window, bg=color, height=50)
        header_frame.pack(fill="x")
        
        title_label = tk.Label(
            header_frame,
            text=title,
            font=("Segoe UI", 16, "bold"),
            fg="white",
            bg=color,
            pady=10
        )
        title_label.pack()
        
        # Message
        message_label = tk.Label(
            self.popup_window,
            text=message,
            font=("Segoe UI", 12),
            fg="#2c3e50",
            bg="white",
            pady=20,
            wraplength=350
        )
        message_label.pack()
        
        # Auto-close after 3 seconds
        self.popup_window.after(3000, lambda: self.close_popup())

    def close_popup(self):
        """Close the popup window"""
        if self.popup_window is not None:
            try:
                self.popup_window.destroy()
                self.popup_window = None
            except:
                pass

    def update_preview(self):
        if not self.running:
            return

        with self.lock:
            frame = self.annotated_frame if self.annotated_frame is not None else self.frame     
            

        if frame is not None:
            # Rotate frame 90 degrees clockwise for vertical phone orientation
            frame = cv2.rotate(frame, cv2.ROTATE_90_CLOCKWISE)
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(frame_rgb)
            img.thumbnail((940, 620))
            imgtk = ImageTk.PhotoImage(image=img)
            self.label.imgtk = imgtk
            self.label.config(image=imgtk)

        self.window.after(30, self.update_preview)

    def stop(self):
        self.running = False
        if self.cap is not None:
            self.cap.release()
            self.cap = None
        self.close_popup()
        self.window.destroy()
