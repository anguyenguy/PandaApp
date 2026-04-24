import tkinter as tk
from tkinter import scrolledtext, messagebox, ttk
import json
import os
import requests
from urllib.parse import urlparse
import threading

# ===== CONFIG =====
DOWNLOAD_FOLDER = "downloads"
TIMEOUT = 60

os.makedirs(DOWNLOAD_FOLDER, exist_ok=True)

# ===== HELPERS =====
def get_filename_from_url(url, index):
    parsed = urlparse(url)
    filename = os.path.basename(parsed.path)

    if not filename or not filename.endswith(".mp4"):
        filename = f"video_{index}.mp4"

    return filename


def download_video(url, index):
    try:
        filename = get_filename_from_url(url, index)
        filepath = os.path.join(DOWNLOAD_FOLDER, filename)

        response = requests.get(url, stream=True, timeout=TIMEOUT)
        response.raise_for_status()

        total_size = int(response.headers.get("content-length", 0))
        downloaded = 0

        with open(filepath, "wb") as f:
            for chunk in response.iter_content(chunk_size=1024 * 256):
                if chunk:
                    f.write(chunk)
                    downloaded += len(chunk)

                    if total_size > 0:
                        percent = int(downloaded * 100 / total_size)
                        file_progress["value"] = percent
                        root.update_idletasks()

        return f"✅ {filename}"

    except Exception as e:
        return f"❌ Error {index}: {str(e)}"


# ===== MAIN LOGIC =====
def start_download():
    thread = threading.Thread(target=process_download)
    thread.start()


def process_download():
    input_data = input_text.get("1.0", tk.END).strip()

    if not input_data:
        messagebox.showwarning("Warning", "Dán JSON vào đã 😅")
        return

    try:
        data = json.loads(input_data)

        if not isinstance(data, list):
            raise ValueError("Input phải là array URL")

        total = len(data)
        overall_progress["maximum"] = total

        log(f"🔍 Tổng {total} video")

        for i, url in enumerate(data, start=1):
            log(f"⬇️ Đang tải {i}/{total}")

            file_progress["value"] = 0
            root.update_idletasks()

            result = download_video(url, i)
            log(result)

            overall_progress["value"] = i
            root.update_idletasks()

        log("🎉 Tải xong toàn bộ!")

    except Exception as e:
        messagebox.showerror("Error", str(e))


def log(msg):
    log_box.insert(tk.END, msg + "\n")
    log_box.see(tk.END)


# ===== UI =====
root = tk.Tk()
root.title("Video Downloader Tool")
root.geometry("750x550")

# Input
tk.Label(root, text="Dán JSON array URL vào đây:").pack()

input_text = scrolledtext.ScrolledText(root, height=8)
input_text.pack(fill="both", padx=10, pady=5)

# Button
tk.Button(root, text="Tải Video", command=start_download, bg="green", fg="white").pack(pady=10)

# Progress file
tk.Label(root, text="Tiến trình file:").pack()
file_progress = ttk.Progressbar(root, length=600)
file_progress.pack(pady=5)

# Progress tổng
tk.Label(root, text="Tiến trình tổng:").pack()
overall_progress = ttk.Progressbar(root, length=600)
overall_progress.pack(pady=5)

# Log
log_box = scrolledtext.ScrolledText(root, height=10)
log_box.pack(fill="both", padx=10, pady=5)

root.mainloop()