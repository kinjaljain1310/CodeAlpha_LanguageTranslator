"""
Language Translation Tool
CodeAlpha Internship - Task 1

Features:
- Tkinter GUI: text input + source/target language dropdowns
- Uses deep-translator (GoogleTranslator backend) to translate text
- Sends text, gets translated response, displays it on screen
- Optional: Copy-to-clipboard button + Text-to-Speech button
- Modern dark-themed UI with card layout and hover effects

Install dependencies first:
    pip install deep-translator pyperclip pyttsx3
"""

import tkinter as tk
from tkinter import ttk, messagebox
from deep_translator import GoogleTranslator
import threading

# Optional libraries (app still works if these aren't installed)
try:
    import pyperclip
    CLIPBOARD_AVAILABLE = True
except ImportError:
    CLIPBOARD_AVAILABLE = False

try:
    import pyttsx3
    TTS_AVAILABLE = True
except ImportError:
    TTS_AVAILABLE = False


# ---------------- COLOR PALETTE ----------------
BG_DARK = "#0f1117"          # app background
CARD_BG = "#1a1d29"          # card panels
CARD_BG_LIGHT = "#232635"    # text boxes
ACCENT = "#7c5cff"           # primary purple accent
ACCENT_HOVER = "#6a4bef"
ACCENT_SOFT = "#2a2547"
TEXT_MAIN = "#f4f4f8"
TEXT_MUTED = "#9295a5"
OUTPUT_BG = "#1c2333"
SUCCESS = "#5ce0a8"
BORDER = "#2c2f3f"


# ---- Supported languages (code : display name) ----
LANGUAGES = {
    "auto": "Auto Detect",
    "en": "English",
    "hi": "Hindi",
    "fr": "French",
    "es": "Spanish",
    "de": "German",
    "it": "Italian",
    "ja": "Japanese",
    "ko": "Korean",
    "zh-CN": "Chinese (Simplified)",
    "ar": "Arabic",
    "ru": "Russian",
    "pt": "Portuguese",
    "bn": "Bengali",
    "ur": "Urdu",
    "ta": "Tamil",
    "te": "Telugu",
    "gu": "Gujarati",
    "mr": "Marathi",
}


class HoverButton(tk.Button):
    """A tk.Button with smooth hover color transitions."""
    def __init__(self, master, bg, hover_bg, fg="white", **kwargs):
        super().__init__(master, bg=bg, fg=fg, activebackground=hover_bg,
                          activeforeground=fg, relief="flat", bd=0,
                          cursor="hand2", **kwargs)
        self._bg = bg
        self._hover_bg = hover_bg
        self.bind("<Enter>", lambda e: self.config(bg=self._hover_bg))
        self.bind("<Leave>", lambda e: self.config(bg=self._bg))


class TranslatorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Language Translation Tool")
        self.root.geometry("780x680")
        self.root.minsize(780, 680)
        self.root.configure(bg=BG_DARK)

        self._setup_styles()
        self.tts_engine = pyttsx3.init() if TTS_AVAILABLE else None
        self._build_ui()

    # ---------------- STYLES ----------------
    def _setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Modern.TCombobox",
            fieldbackground=CARD_BG_LIGHT,
            background=CARD_BG_LIGHT,
            foreground=TEXT_MAIN,
            arrowcolor=TEXT_MAIN,
            bordercolor=BORDER,
            lightcolor=CARD_BG_LIGHT,
            darkcolor=CARD_BG_LIGHT,
            borderwidth=0,
            relief="flat",
            padding=8,
        )
        style.map(
            "Modern.TCombobox",
            fieldbackground=[("readonly", CARD_BG_LIGHT)],
            foreground=[("readonly", TEXT_MAIN)],
            background=[("readonly", CARD_BG_LIGHT)],
        )
        self.root.option_add("*TCombobox*Listbox.background", CARD_BG_LIGHT)
        self.root.option_add("*TCombobox*Listbox.foreground", TEXT_MAIN)
        self.root.option_add("*TCombobox*Listbox.selectBackground", ACCENT)
        self.root.option_add("*TCombobox*Listbox.selectForeground", "white")
        self.root.option_add("*TCombobox*Listbox.font", ("Segoe UI", 10))

    # ---------------- UI SETUP ----------------
    def _build_ui(self):
        # ===== Header =====
        header = tk.Frame(self.root, bg=BG_DARK)
        header.pack(fill="x", padx=36, pady=(28, 18))

        tk.Label(
            header, text="🌐  Language Translator",
            font=("Segoe UI", 22, "bold"), bg=BG_DARK, fg=TEXT_MAIN
        ).pack(anchor="w")
        tk.Label(
            header, text="Translate text instantly across 18 languages",
            font=("Segoe UI", 10), bg=BG_DARK, fg=TEXT_MUTED
        ).pack(anchor="w", pady=(2, 0))

        # ===== Language selector card =====
        lang_card = tk.Frame(self.root, bg=CARD_BG, highlightbackground=BORDER,
                              highlightthickness=1)
        lang_card.pack(fill="x", padx=36, pady=(0, 18))

        lang_inner = tk.Frame(lang_card, bg=CARD_BG)
        lang_inner.pack(fill="x", padx=20, pady=16)
        lang_inner.columnconfigure(0, weight=1)
        lang_inner.columnconfigure(2, weight=1)

        from_box = tk.Frame(lang_inner, bg=CARD_BG)
        from_box.grid(row=0, column=0, sticky="ew")
        tk.Label(from_box, text="FROM", font=("Segoe UI", 8, "bold"),
                 bg=CARD_BG, fg=TEXT_MUTED).pack(anchor="w", pady=(0, 4))
        self.source_lang = ttk.Combobox(
            from_box, values=list(LANGUAGES.values()), state="readonly",
            style="Modern.TCombobox", font=("Segoe UI", 10)
        )
        self.source_lang.current(0)
        self.source_lang.pack(fill="x", ipady=4)

        swap_btn = HoverButton(
            lang_inner, text="⇄", bg=ACCENT_SOFT, hover_bg=ACCENT,
            fg=TEXT_MAIN, font=("Segoe UI", 13, "bold"), width=3, height=1,
            command=self.swap_languages
        )
        swap_btn.grid(row=0, column=1, padx=14, sticky="s", pady=(18, 0))

        to_box = tk.Frame(lang_inner, bg=CARD_BG)
        to_box.grid(row=0, column=2, sticky="ew")
        tk.Label(to_box, text="TO", font=("Segoe UI", 8, "bold"),
                 bg=CARD_BG, fg=TEXT_MUTED).pack(anchor="w", pady=(0, 4))
        self.target_lang = ttk.Combobox(
            to_box, values=list(LANGUAGES.values()), state="readonly",
            style="Modern.TCombobox", font=("Segoe UI", 10)
        )
        self.target_lang.current(1)
        self.target_lang.pack(fill="x", ipady=4)

        # ===== Input card =====
        input_card = tk.Frame(self.root, bg=CARD_BG, highlightbackground=BORDER,
                               highlightthickness=1)
        input_card.pack(fill="both", expand=False, padx=36, pady=(0, 14))

        input_header = tk.Frame(input_card, bg=CARD_BG)
        input_header.pack(fill="x", padx=18, pady=(14, 0))
        tk.Label(input_header, text="Enter text", font=("Segoe UI", 10, "bold"),
                 bg=CARD_BG, fg=TEXT_MAIN).pack(side="left")

        self.input_text = tk.Text(
            input_card, height=6, font=("Segoe UI", 11), wrap="word",
            bg=CARD_BG_LIGHT, fg=TEXT_MAIN, insertbackground=TEXT_MAIN,
            relief="flat", bd=0, padx=14, pady=12
        )
        self.input_text.pack(fill="x", padx=18, pady=14)

        # ===== Translate button =====
        self.translate_btn = HoverButton(
            self.root, text="Translate  →", bg=ACCENT, hover_bg=ACCENT_HOVER,
            fg="white", font=("Segoe UI", 11, "bold"), padx=24, pady=10,
            command=self.start_translate_thread
        )
        self.translate_btn.pack(pady=(0, 16))

        # ===== Output card =====
        output_card = tk.Frame(self.root, bg=CARD_BG, highlightbackground=BORDER,
                                highlightthickness=1)
        output_card.pack(fill="both", expand=True, padx=36, pady=(0, 12))

        output_header = tk.Frame(output_card, bg=CARD_BG)
        output_header.pack(fill="x", padx=18, pady=(14, 0))
        tk.Label(output_header, text="Translation", font=("Segoe UI", 10, "bold"),
                 bg=CARD_BG, fg=TEXT_MAIN).pack(side="left")

        self.output_text = tk.Text(
            output_card, height=6, font=("Segoe UI", 11), wrap="word",
            bg=OUTPUT_BG, fg=SUCCESS, insertbackground=TEXT_MAIN,
            relief="flat", bd=0, padx=14, pady=12
        )
        self.output_text.pack(fill="both", expand=True, padx=18, pady=14)

        # ===== Action buttons + status =====
        footer = tk.Frame(self.root, bg=BG_DARK)
        footer.pack(fill="x", padx=36, pady=(0, 22))

        btn_row = tk.Frame(footer, bg=BG_DARK)
        btn_row.pack(side="left")

        copy_btn = HoverButton(
            btn_row, text="📋  Copy", bg=CARD_BG_LIGHT, hover_bg=BORDER,
            fg=TEXT_MAIN, font=("Segoe UI", 10), padx=16, pady=8,
            command=self.copy_to_clipboard
        )
        copy_btn.pack(side="left", padx=(0, 10))

        speak_btn = HoverButton(
            btn_row, text="🔊  Speak", bg=CARD_BG_LIGHT, hover_bg=BORDER,
            fg=TEXT_MAIN, font=("Segoe UI", 10), padx=16, pady=8,
            command=self.speak_text
        )
        speak_btn.pack(side="left")

        self.status_label = tk.Label(
            footer, text="", bg=BG_DARK, fg=TEXT_MUTED, font=("Segoe UI", 9)
        )
        self.status_label.pack(side="right")

    # ---------------- LOGIC ----------------
    def get_lang_code(self, display_name):
        for code, name in LANGUAGES.items():
            if name == display_name:
                return code
        return "en"

    def swap_languages(self):
        s, t = self.source_lang.get(), self.target_lang.get()
        if s != "Auto Detect":
            self.target_lang.set(s)
            self.source_lang.set(t)

    def start_translate_thread(self):
        threading.Thread(target=self.translate_text, daemon=True).start()

    def translate_text(self):
        text = self.input_text.get("1.0", tk.END).strip()
        if not text:
            messagebox.showwarning("Input needed", "Please enter some text to translate.")
            return

        src_code = self.get_lang_code(self.source_lang.get())
        tgt_code = self.get_lang_code(self.target_lang.get())

        self._set_status("Translating…", TEXT_MUTED)
        self.translate_btn.config(state="disabled", text="Translating…")

        try:
            translated = GoogleTranslator(source=src_code, target=tgt_code).translate(text)
            self.output_text.delete("1.0", tk.END)
            self.output_text.insert(tk.END, translated)
            self._set_status("✓ Translated", SUCCESS)
        except Exception as e:
            messagebox.showerror("Translation Error", f"Something went wrong:\n{e}")
            self._set_status("Error occurred", "#ff6b6b")
        finally:
            self.translate_btn.config(state="normal", text="Translate  →")

    def _set_status(self, text, color):
        self.status_label.config(text=text, fg=color)

    def copy_to_clipboard(self):
        text = self.output_text.get("1.0", tk.END).strip()
        if not text:
            return
        if CLIPBOARD_AVAILABLE:
            pyperclip.copy(text)
        else:
            self.root.clipboard_clear()
            self.root.clipboard_append(text)
        self._set_status("✓ Copied to clipboard", SUCCESS)

    def speak_text(self):
        text = self.output_text.get("1.0", tk.END).strip()
        if not text:
            return
        if not TTS_AVAILABLE:
            messagebox.showinfo("Not available", "Install pyttsx3 to enable text-to-speech:\npip install pyttsx3")
            return
        threading.Thread(target=self._speak, args=(text,), daemon=True).start()

    def _speak(self, text):
        self.tts_engine.say(text)
        self.tts_engine.runAndWait()


if __name__ == "__main__":
    root = tk.Tk()
    app = TranslatorApp(root)
    root.mainloop()
