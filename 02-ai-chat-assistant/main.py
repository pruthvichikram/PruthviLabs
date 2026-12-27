
import tkinter as tk
from tkinter import scrolledtext
import threading
from datetime import datetime
from assistant import get_ai_response

BG = "#0b1120"
PANEL = "#111c30"
INPUT_BG = "#18263d"
ACCENT = "#38bdf8"
TEXT = "#e5edf8"


class CyberMind:
    def __init__(self, root):
        self.root = root
        self.root.title("CyberMind AI Assistant")
        self.root.geometry("1000x700")
        self.root.minsize(700, 500)
        self.root.configure(bg=BG)

        self.history = []
        self.busy = False

        self.build_ui()
        self.add_message(
            "CyberMind",
            "Hello! I'm CyberMind AI. Ask me anything."
        )

    def build_ui(self):
        self.root.grid_rowconfigure(1, weight=1)
        self.root.grid_columnconfigure(0, weight=1)

        header = tk.Frame(self.root, bg=PANEL, height=75)
        header.grid(row=0, column=0, sticky="ew")
        header.grid_propagate(False)

        tk.Label(
            header, text="CYBERMIND",
            font=("Segoe UI", 20, "bold"),
            fg=ACCENT, bg=PANEL
        ).pack(side="left", padx=25, pady=15)

        self.status = tk.Label(
            header, text="● ONLINE",
            font=("Segoe UI", 10, "bold"),
            fg="#4ade80", bg=PANEL
        )
        self.status.pack(side="right", padx=25)

        self.chat = scrolledtext.ScrolledText(
            self.root,
            wrap="word",
            font=("Segoe UI", 11),
            bg=BG,
            fg=TEXT,
            insertbackground=TEXT,
            relief="flat",
            padx=20,
            pady=15,
            state="disabled"
        )
        self.chat.grid(
            row=1, column=0,
            sticky="nsew",
            padx=20, pady=15
        )

        self.chat.tag_config(
            "user", foreground=ACCENT,
            font=("Segoe UI", 11, "bold")
        )
        self.chat.tag_config(
            "bot", foreground="#4ade80",
            font=("Segoe UI", 11, "bold")
        )
        self.chat.tag_config(
            "body", foreground=TEXT,
            font=("Segoe UI", 11)
        )
        self.chat.tag_config(
            "time", foreground="#8495ad",
            font=("Segoe UI", 8)
        )

        bottom = tk.Frame(self.root, bg=PANEL, padx=12, pady=12)
        bottom.grid(row=2, column=0, sticky="ew", padx=20, pady=(0, 15))
        bottom.grid_columnconfigure(0, weight=1)

        self.entry = tk.Entry(
            bottom,
            font=("Segoe UI", 12),
            bg=INPUT_BG,
            fg=TEXT,
            insertbackground=TEXT,
            relief="flat",
            bd=0
        )
        self.entry.grid(
            row=0, column=0,
            sticky="ew",
            padx=(0, 12),
            ipady=12
        )
        self.entry.bind("<Return>", lambda event: self.send_message())

        self.send_button = tk.Button(
            bottom,
            text="SEND",
            command=self.send_message,
            bg=ACCENT,
            fg=BG,
            activebackground="#7dd3fc",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padx=25,
            pady=10,
            cursor="hand2"
        )
        self.send_button.grid(row=0, column=1)

        tk.Label(
            self.root,
            text="Powered by Google Gemini AI",
            bg=BG, fg="#8495ad",
            font=("Segoe UI", 8)
        ).grid(row=3, column=0, pady=(0, 7))

        self.entry.focus_set()

    def add_message(self, sender, message):
        self.chat.configure(state="normal")
        time = datetime.now().strftime("%H:%M")

        tag = "user" if sender == "You" else "bot"

        self.chat.insert("end", f"{sender}  ", tag)
        self.chat.insert("end", f"{time}\n", "time")
        self.chat.insert("end", message + "\n\n", "body")

        self.chat.configure(state="disabled")
        self.chat.see("end")

    def send_message(self):
        if self.busy:
            return

        message = self.entry.get().strip()
        if not message:
            return

        self.entry.delete(0, "end")
        self.add_message("You", message)

        self.busy = True
        self.send_button.configure(state="disabled", text="WAIT")
        self.status.configure(text="● THINKING", fg="#facc15")

        self.add_message("CyberMind", "Thinking...")

        threading.Thread(
            target=self.get_response,
            args=(message,),
            daemon=True
        ).start()

    def get_response(self, message):
        try:
            answer = get_ai_response(message, self.history.copy())

            self.history.extend([
                {"role": "user", "text": message},
                {"role": "model", "text": answer}
            ])

            self.root.after(
                0, lambda: self.finish_response(answer, None)
            )

        except Exception as error:
            self.root.after(
                0, lambda: self.finish_response(None, str(error))
            )

    def finish_response(self, answer, error):
        self.chat.configure(state="normal")

        # Remove the temporary Thinking message.
        end = self.chat.index("end-1c")
        start = self.chat.search(
            "CyberMind  ", "1.0", backwards=True, stopindex=end
        )

        if start:
            line_start = self.chat.index(f"{start} linestart")
            self.chat.delete(line_start, "end")

        self.chat.configure(state="disabled")

        if error:
            self.add_message("CyberMind", "Error: " + error)
            self.status.configure(text="● ERROR", fg="#f87171")
        else:
            self.add_message("CyberMind", answer)
            self.status.configure(text="● ONLINE", fg="#4ade80")

        self.busy = False
        self.send_button.configure(state="normal", text="SEND")
        self.entry.focus_set()


if __name__ == "__main__":
    root = tk.Tk()
    app = CyberMind(root)
    root.mainloop()
