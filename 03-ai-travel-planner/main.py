
import os
import threading
import tkinter as tk
from tkinter import ttk, messagebox
from tkinter.scrolledtext import ScrolledText
import requests

BG = "#0b1120"
PANEL = "#111c30"
INPUT = "#1b2a42"
ACCENT = "#38bdf8"
WHITE = "#e5edf8"
MUTED = "#94a3b8"

MODEL = "gemini-3.5-flash-lite"


class TravelPlanner:
    def __init__(self, root):
        self.root = root
        self.root.title("Voyage AI | Smart Travel Planner")
        self.root.geometry("1120x760")
        self.root.minsize(850, 650)
        self.root.configure(bg=BG)

        self.build_ui()

    def build_ui(self):
        header = tk.Frame(self.root, bg=PANEL, height=85)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header, text="VOYAGE AI",
            font=("Segoe UI", 22, "bold"),
            fg=ACCENT, bg=PANEL
        ).pack(side="left", padx=25, pady=17)

        tk.Label(
            header, text="YOUR PERSONAL AI TRAVEL PLANNER",
            font=("Segoe UI", 9, "bold"),
            fg=MUTED, bg=PANEL
        ).pack(side="left", padx=8, pady=25)

        self.status = tk.Label(
            header, text="● READY",
            font=("Segoe UI", 9, "bold"),
            fg="#4ade80", bg=PANEL
        )
        self.status.pack(side="right", padx=25)

        body = tk.Frame(self.root, bg=BG)
        body.pack(fill="both", expand=True, padx=22, pady=18)

        left = tk.Frame(body, bg=PANEL, width=320)
        left.pack(side="left", fill="y", padx=(0, 15))
        left.pack_propagate(False)

        tk.Label(
            left, text="Plan your journey",
            font=("Segoe UI", 17, "bold"),
            fg=WHITE, bg=PANEL
        ).pack(anchor="w", padx=18, pady=(20, 4))

        tk.Label(
            left, text="Tell us what your perfect trip looks like.",
            font=("Segoe UI", 9),
            fg=MUTED, bg=PANEL
        ).pack(anchor="w", padx=18, pady=(0, 18))

        self.destination = self.add_field(left, "DESTINATION", "e.g. Goa")
        self.origin = self.add_field(left, "STARTING CITY", "e.g. Nagpur")
        self.days = self.add_field(left, "TRIP DURATION (DAYS)", "3")
        self.budget = self.add_field(left, "TOTAL BUDGET (INR)", "15000")
        self.travelers = self.add_field(left, "NUMBER OF TRAVELLERS", "2")

        tk.Label(
            left, text="TRAVEL INTERESTS",
            font=("Segoe UI", 8, "bold"),
            fg=MUTED, bg=PANEL
        ).pack(anchor="w", padx=18, pady=(12, 5))

        self.interests = tk.StringVar(value="Food, sightseeing, beaches")
        interest_entry = tk.Entry(
            left, textvariable=self.interests,
            font=("Segoe UI", 10), bg=INPUT, fg=WHITE,
            insertbackground=WHITE, relief="flat"
        )
        interest_entry.pack(fill="x", padx=18, ipady=9)

        self.generate_button = tk.Button(
            left, text="✦  GENERATE MY TRIP",
            command=self.generate,
            font=("Segoe UI", 10, "bold"),
            bg=ACCENT, fg=BG,
            activebackground="#7dd3fc",
            relief="flat", cursor="hand2",
            pady=13
        )
        self.generate_button.pack(fill="x", padx=18, pady=22)

        tk.Label(
            left,
            text="Powered by Google Gemini AI",
            font=("Segoe UI", 8),
            fg=MUTED, bg=PANEL
        ).pack(side="bottom", pady=15)

        right = tk.Frame(body, bg=PANEL)
        right.pack(side="left", fill="both", expand=True)

        output_header = tk.Frame(right, bg=PANEL)
        output_header.pack(fill="x", padx=18, pady=17)

        tk.Label(
            output_header, text="Your travel itinerary",
            font=("Segoe UI", 16, "bold"),
            fg=WHITE, bg=PANEL
        ).pack(side="left")

        self.copy_button = tk.Button(
            output_header, text="COPY",
            command=self.copy_itinerary,
            font=("Segoe UI", 8, "bold"),
            bg=INPUT, fg=ACCENT,
            relief="flat", padx=15, pady=7,
            cursor="hand2"
        )
        self.copy_button.pack(side="right")

        self.output = ScrolledText(
            right, wrap="word",
            font=("Segoe UI", 10),
            bg=BG, fg=WHITE,
            insertbackground=WHITE,
            relief="flat", bd=0,
            padx=18, pady=18
        )
        self.output.pack(fill="both", expand=True, padx=15, pady=(0, 15))

        self.output.insert(
            "1.0",
            "WELCOME TO VOYAGE AI\n\n"
            "Your next adventure starts here.\n\n"
            "1. Enter your destination and starting city.\n"
            "2. Set your trip duration and total budget in INR.\n"
            "3. Add your travel interests.\n"
            "4. Click GENERATE MY TRIP.\n\n"
            "Your AI-generated itinerary will appear here."
        )
        self.output.configure(state="disabled")

    def add_field(self, parent, label, placeholder):
        tk.Label(
            parent, text=label,
            font=("Segoe UI", 8, "bold"),
            fg=MUTED, bg=PANEL
        ).pack(anchor="w", padx=18, pady=(9, 5))

        variable = tk.StringVar(value=placeholder)

        entry = tk.Entry(
            parent, textvariable=variable,
            font=("Segoe UI", 10),
            bg=INPUT, fg=WHITE,
            insertbackground=WHITE,
            relief="flat"
        )
        entry.pack(fill="x", padx=18, ipady=9)

        return variable

    def generate(self):
        destination = self.destination.get().strip()
        origin = self.origin.get().strip()
        days = self.days.get().strip()
        budget = self.budget.get().strip()
        travelers = self.travelers.get().strip()
        interests = self.interests.get().strip()

        if not all([destination, origin, days, budget, travelers]):
            messagebox.showwarning("Missing details", "Please complete all travel fields.")
            return

        try:
            days_number = int(days)
            budget_number = float(budget)
            traveler_number = int(travelers)

            if not 1 <= days_number <= 30:
                raise ValueError("Trip duration must be between 1 and 30 days.")
            if budget_number <= 0 or traveler_number <= 0:
                raise ValueError("Budget and traveller count must be greater than zero.")

        except ValueError as error:
            messagebox.showerror("Invalid details", str(error))
            return

        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            messagebox.showerror(
                "API key missing",
                'Set your Gemini API key in PowerShell first:\n\n'
                '$env:GEMINI_API_KEY="YOUR_NEW_API_KEY"'
            )
            return

        prompt = f"""
Create a practical travel itinerary using these details:

Starting city: {origin}
Destination: {destination}
Duration: {days_number} days
Total budget: INR {budget_number:,.0f}
Number of travellers: {traveler_number}
Interests: {interests or "General sightseeing"}

Include:
1. A short trip overview.
2. A day-by-day itinerary with morning, afternoon and evening activities.
3. Estimated costs in INR for transport, accommodation, food and activities.
4. A total estimated budget breakdown.
5. Local transport suggestions.
6. Useful packing and travel tips.
7. Suggestions to stay within the given budget.

Be realistic. Clearly label estimates and assumptions.
Do not invent confirmed bookings, live prices, opening hours or availability.
If information may change, tell the user to verify it before travelling.
Use clear headings and readable formatting.
"""

        self.generate_button.configure(state="disabled", text="GENERATING...")
        self.status.configure(text="● CREATING ITINERARY", fg="#facc15")
        self.show_output("Planning your trip with Gemini AI...\nPlease wait.")

        threading.Thread(
            target=self.call_gemini,
            args=(api_key, prompt),
            daemon=True
        ).start()

    def call_gemini(self, api_key, prompt):
        url = (
            "https://generativelanguage.googleapis.com/v1beta/"
            f"models/{MODEL}:generateContent"
        )

        payload = {
            "contents": [
                {"parts": [{"text": prompt}]}
            ],
            "generationConfig": {
                "temperature": 0.7,
                "maxOutputTokens": 3500
            }
        }

        try:
            response = requests.post(
                url,
                params={"key": api_key},
                json=payload,
                timeout=90
            )

            if response.status_code != 200:
                try:
                    detail = response.json().get("error", {}).get(
                        "message", response.text
                    )
                except ValueError:
                    detail = response.text

                raise RuntimeError(f"Gemini API error: {detail}")

            data = response.json()
            candidates = data.get("candidates", [])

            if not candidates:
                raise RuntimeError("Gemini returned no itinerary.")

            parts = candidates[0].get("content", {}).get("parts", [])
            answer = "\n".join(
                part.get("text", "") for part in parts
            ).strip()

            if not answer:
                raise RuntimeError("The generated itinerary was empty.")

            self.root.after(0, lambda: self.finish(answer, None))

        except Exception as error:
            self.root.after(0, lambda: self.finish(None, str(error)))

    def finish(self, answer, error):
        if error:
            self.show_output("Unable to generate your itinerary.\n\n" + error)
            self.status.configure(text="● ERROR", fg="#f87171")
        else:
            self.show_output(answer)
            self.status.configure(text="● ITINERARY READY", fg="#4ade80")

        self.generate_button.configure(
            state="normal", text="✦  GENERATE MY TRIP"
        )

    def show_output(self, text):
        self.output.configure(state="normal")
        self.output.delete("1.0", "end")
        self.output.insert("1.0", text)
        self.output.configure(state="disabled")

    def copy_itinerary(self):
        content = self.output.get("1.0", "end-1c")
        self.root.clipboard_clear()
        self.root.clipboard_append(content)
        self.status.configure(text="● COPIED", fg="#4ade80")


if __name__ == "__main__":
    root = tk.Tk()
    app = TravelPlanner(root)
    root.mainloop()
