import subprocess
import time
import threading
import tkinter as tk
from tkinter import ttk
import pyautogui


# ---------------- GUI Setup ----------------
class LauncherGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("RDLPS")
        self.root.geometry("400x150")
        self.progress = ttk.Progressbar(root, orient="horizontal", length=300, mode="determinate")
        self.progress.pack(pady=30)
        self.label = tk.Label(root, text="Starting...")
        self.label.pack()
        self.progress["maximum"] = 100

        # Start the process in a thread so GUI doesn't freeze
        threading.Thread(target=self.run_sequence).start()

    def update_status(self, text, progress_value):
        self.label.config(text=text)
        self.progress["value"] = progress_value
        self.root.update_idletasks()

    def run_sequence(self):
        try:

            self.update_status("Generating Keys...", 5)
            subprocess.Popen(["python", "C:/Users/tauru/Downloads/DLDS_DLPS/generate_key.py"])
            time.sleep(20)

            self.update_status("Launching fl_server.py...", 10)
            server_process = subprocess.Popen(
                ["python", "C:/Users/tauru/Downloads/DLDS_DLPS/fl_server.py"],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True
            )

            # Wait for log line
            self.update_status("Waiting for server log...", 25)
            while True:
                line = server_process.stdout.readline()
                if not line:
                    break
                print("[SERVER]", line.strip())
                if "Requesting initial parameters from one random client" in line:
                    break

            self.update_status("Launching first client...", 40)
            subprocess.Popen(["python", "C:/Users/tauru/Downloads/DLDS_DLPS/fl_client.py"])
            time.sleep(20)

            self.update_status("Launching second client...", 80)
            subprocess.Popen(["python", "C:/Users/tauru/Downloads/DLDS_DLPS/fl_client.py"])

            time.sleep(120)
            self.update_status("Launching app.py...", 100)
            subprocess.Popen(["python", "C:/Users/tauru/Downloads/DLDS_DLPS/server/app.py"])

            self.update_status("All processes launched!", 130)
            pyautogui.alert("Federated Learning setup complete!\nAll components are running.")
        except Exception as e:
            pyautogui.alert(f"Error occurred: {str(e)}")


# ---------------- Start GUI ----------------
if __name__ == "__main__":
    root = tk.Tk()
    app = LauncherGUI(root)
    root.mainloop()
