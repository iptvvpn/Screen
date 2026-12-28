import os
import sys
import socket
import subprocess
import tkinter as tk
from tkinter import messagebox

def resource_path(relative_path):
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.abspath("."), relative_path)

def get_local_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
    except Exception:
        ip = "127.0.0.1"
    finally:
        s.close()
    return ip

class ScreenStreamerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Screen to DVR - البث المباشر")
        self.root.geometry("440x240")
        self.root.resizable(False, False)
        
        self.mediamtx_proc = None
        self.ffmpeg_proc = None
        self.ip = get_local_ip()
        self.rtsp_url = f"rtsp://{self.ip}:8554/pc_screen"

        tk.Label(root, text="رابط الكاميرا لإضافته في جهاز DVR:", font=("Arial", 11, "bold")).pack(pady=(15, 5))
        
        url_frame = tk.Frame(root)
        url_frame.pack(pady=5)

        self.url_entry = tk.Entry(url_frame, width=32, justify="center", font=("Arial", 10))
        self.url_entry.insert(0, self.rtsp_url)
        self.url_entry.config(state="readonly")
        self.url_entry.grid(row=0, column=0, padx=5)

        tk.Button(url_frame, text="نسخ الرابط", command=self.copy_url, bg="#007bff", fg="white").grid(row=0, column=1)

        self.status_label = tk.Label(root, text="الحالة: جاري التشغيل...", fg="orange", font=("Arial", 10, "bold"))
        self.status_label.pack(pady=10)

        btn_frame = tk.Frame(root)
        btn_frame.pack(pady=10)

        self.start_btn = tk.Button(btn_frame, text="بدء البث", bg="#28a745", fg="white", width=12, command=self.start_stream)
        self.start_btn.grid(row=0, column=0, padx=10)

        self.stop_btn = tk.Button(btn_frame, text="إيقاف البث", bg="#dc3545", fg="white", width=12, command=self.stop_stream)
        self.stop_btn.grid(row=0, column=1, padx=10)

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        # بدء البث تلقائياً بعد نصف ثانية من فتح البرنامج
        self.root.after(500, self.start_stream)

    def copy_url(self):
        self.root.clipboard_clear()
        self.root.clipboard_append(self.rtsp_url)
        messagebox.showinfo("تم النسخ", "تم نسخ رابط RTSP بنجاح!")

    def start_stream(self):
        if self.ffmpeg_proc and self.ffmpeg_proc.poll() is None:
            return
        try:
            mediamtx_bin = resource_path("mediamtx.exe")
            ffmpeg_bin = resource_path("ffmpeg.exe")

            self.mediamtx_proc = subprocess.Popen([mediamtx_bin], creationflags=subprocess.CREATE_NO_WINDOW)
            
            ffmpeg_cmd = [
                ffmpeg_bin,
                "-f", "gdigrab",
                "-framerate", "15",
                "-i", "desktop",
                "-vcodec", "libx264",
                "-preset", "ultrafast",
                "-tune", "zerolatency",
                "-pix_fmt", "yuv420p",
                "-f", "rtsp",
                "rtsp://127.0.0.1:8554/pc_screen"
            ]
            self.ffmpeg_proc = subprocess.Popen(ffmpeg_cmd, creationflags=subprocess.CREATE_NO_WINDOW)
            
            self.status_label.config(text="الحالة: البث يعمل الآن متصل بالشبكة", fg="green")
            self.start_btn.config(state="disabled")
            self.stop_btn.config(state="normal")
        except Exception as e:
            self.status_label.config(text="الحالة: فشل التشغيل", fg="red")
            messagebox.showerror("خطأ", f"تأكد من وجود الملفات الأساسية:\n{e}")

    def stop_stream(self):
        if self.ffmpeg_proc:
            self.ffmpeg_proc.terminate()
            self.ffmpeg_proc = None
        if self.mediamtx_proc:
            self.mediamtx_proc.terminate()
            self.mediamtx_proc = None
        self.status_label.config(text="الحالة: متوقف", fg="red")
        self.start_btn.config(state="normal")
        self.stop_btn.config(state="disabled")

    def on_close(self):
        self.stop_stream()
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = ScreenStreamerApp(root)
    root.mainloop()
