import tkinter as tk
from tkinter import scrolledtext
import threading
import time
import sys

from coap.server import CoAPServeR

class StdoutRedirector:
    def __init__(self, text_widget):
        self.text_widget = text_widget

    def write(self, s):
        self.text_widget.insert(tk.END, s)
        self.text_widget.see(tk.END)

    def flush(self):
        pass

class ServerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("CoAP Server GUI")

        self.server = None
        self.server_thread = None

        # butoane
        self.start_btn = tk.Button(root, text="Start Server", width=20, command=self.start_server)
        self.start_btn.pack(pady=5)

        self.stop_btn = tk.Button(root, text="Stop Server", width=20, command=self.stop_server)
        self.stop_btn.pack(pady=5)

        # zona log
        self.log_area = scrolledtext.ScrolledText(root, width=80, height=20)
        self.log_area.pack(padx=10, pady=10)

        sys.stdout = StdoutRedirector(self.log_area)

        self.log("GUI ready.")

    def log(self, msg):
        self.log_area.insert(tk.END, msg + "\n")
        self.log_area.see(tk.END)

    def start_server(self):
        if self.server_thread and self.server_thread.is_alive():
            self.log("Server already running.")
            return

        self.log("Starting CoAP server...")

        self.server = CoAPServeR()

        def run_server():
            try:
                self.server.serve_forever()
            except Exception as e:
                self.log(f"Server error: {e}")
            finally:
                self.server_thread = None

        self.server_thread = threading.Thread(target=run_server, daemon=True)
        self.server_thread.start()

        self.log("Server started on port 5683.")
        self.log("Waiting for CoAP clients...")

    def stop_server(self):
        if self.server:
            self.log("Stopping server...")
            self.server.running = False

            import socket
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                sock.sendto(b"", ("127.0.0.1", 5683))
                sock.close()
            except:
                pass

            if self.server_thread:
                self.server_thread.join(timeout=1)

            self.server = None
            self.server_thread = None
            self.log("Server stopped.")
        else:
            self.log("Server not running.")

if __name__ == "__main__":
    root = tk.Tk()
    app = ServerGUI(root)
    root.mainloop()
