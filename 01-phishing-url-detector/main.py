
import tkinter as tk
from tkinter import messagebox
from detector import analyze_url

BG = "#0b1120"
PANEL = "#151f32"
BLUE = "#38bdf8"
WHITE = "#e2e8f0"
MUTED = "#94a3b8"

root = tk.Tk()
root.title("PhishGuard | Cybersecurity Scanner")
root.geometry("850x650")
root.minsize(750, 580)
root.configure(bg=BG)

def scan():
    url = url_entry.get().strip()

    try:
        report = analyze_url(url)
    except ValueError as error:
        messagebox.showerror("Invalid URL", str(error))
        return

    score_label.config(text=f"{report.score}/100")

    if report.verdict == "Low":
        color = "#22c55e"
    elif report.verdict == "Moderate":
        color = "#facc15"
    else:
        color = "#ef4444"

    verdict_label.config(text=report.verdict.upper(), fg=color)
    result_box.config(state="normal")
    result_box.delete("1.0", tk.END)

    result_box.insert(tk.END, f"HOSTNAME\n{report.hostname}\n\n")
    result_box.insert(tk.END, "SECURITY ANALYSIS\n")

    if report.findings:
        for item in report.findings:
            result_box.insert(
                tk.END,
                f"\n[{item['points']} POINTS] {item['rule']}\n"
                f"{item['detail']}\n"
            )
    else:
        result_box.insert(tk.END, "\nNo warning indicators detected.")

    result_box.config(state="disabled")

header = tk.Frame(root, bg=BG)
header.pack(fill="x", padx=35, pady=(25, 10))

tk.Label(header, text="◈  PHISHGUARD",
         font=("Segoe UI", 23, "bold"),
         bg=BG, fg=BLUE).pack(anchor="w")

tk.Label(header, text="CYBERSECURITY  /  URL THREAT ANALYSIS",
         font=("Segoe UI", 9, "bold"),
         bg=BG, fg=MUTED).pack(anchor="w", pady=5)

tk.Frame(root, bg="#26344c", height=1).pack(fill="x", padx=35, pady=12)

tk.Label(root, text="Website Security Scanner",
         font=("Segoe UI", 20, "bold"),
         bg=BG, fg=WHITE).pack(anchor="w", padx=35, pady=(15, 5))

tk.Label(root, text="Analyze a URL for suspicious characteristics.",
         font=("Segoe UI", 10),
         bg=BG, fg=MUTED).pack(anchor="w", padx=35)

input_panel = tk.Frame(root, bg=PANEL, padx=20, pady=20)
input_panel.pack(fill="x", padx=35, pady=20)

tk.Label(input_panel, text="ENTER WEBSITE URL",
         font=("Segoe UI", 9, "bold"),
         bg=PANEL, fg=MUTED).pack(anchor="w")

url_entry = tk.Entry(input_panel, font=("Segoe UI", 12),
                     bg="#0b1120", fg=WHITE,
                     insertbackground=WHITE, relief="flat")
url_entry.pack(fill="x", pady=12, ipady=12)
url_entry.insert(0, "https://example.com")

tk.Button(input_panel, text="  SCAN WEBSITE  →  ",
          font=("Segoe UI", 10, "bold"),
          bg="#0284c7", fg="white",
          activebackground="#0369a1",
          relief="flat", cursor="hand2",
          command=scan, pady=12).pack(anchor="e")

result_panel = tk.Frame(root, bg=PANEL, padx=22, pady=18)
result_panel.pack(fill="both", expand=True, padx=35, pady=(0, 20))

top = tk.Frame(result_panel, bg=PANEL)
top.pack(fill="x")

tk.Label(top, text="SCAN RESULTS",
         font=("Segoe UI", 11, "bold"),
         bg=PANEL, fg=WHITE).pack(side="left")

score_label = tk.Label(top, text="--/100",
                       font=("Segoe UI", 18, "bold"),
                       bg=PANEL, fg=BLUE)
score_label.pack(side="right")

verdict_label = tk.Label(result_panel, text="AWAITING SCAN",
                         font=("Segoe UI", 11, "bold"),
                         bg=PANEL, fg=MUTED)
verdict_label.pack(anchor="w", pady=8)

result_box = tk.Text(result_panel, height=9,
                     bg="#0b1120", fg=WHITE,
                     font=("Consolas", 10),
                     relief="flat", wrap="word",
                     padx=12, pady=12)
result_box.pack(fill="both", expand=True)
result_box.insert("1.0", "Your scan results will appear here.")
result_box.config(state="disabled")

tk.Label(root, text="PHISHGUARD  •  EDUCATIONAL SECURITY TOOL  •  OFFLINE ANALYSIS",
         font=("Segoe UI", 8), bg=BG, fg=MUTED).pack(pady=(0, 12))

root.mainloop()
