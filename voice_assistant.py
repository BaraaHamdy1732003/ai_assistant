import tkinter as tk
from tkinter import scrolledtext, ttk
import threading
import sounddevice as sd
import soundfile as sf
import numpy as np
import requests
import pyttsx3
import queue
import json
import tempfile
import os
from faster_whisper import WhisperModel

# ── Config ────────────────────────────────────────────────────────────────────
OLLAMA_URL   = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "llama3"
SAMPLE_RATE  = 16000
CHANNELS     = 1
WHISPER_SIZE = "base"            # tiny | base | small | medium | large
# ─────────────────────────────────────────────────────────────────────────────


class VoiceAssistant:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("🎙️ Ollama Voice Assistant")
        self.root.geometry("700x600")
        self.root.configure(bg="#1e1e2e")
        self.root.resizable(True, True)

        self.recording      = False
        self.audio_frames   = []
        self.tts_engine     = None
        self.whisper_model  = None
        self.status_queue   = queue.Queue()

        self._build_ui()
        self._load_models_async()
        self._poll_status()

    # ── UI ────────────────────────────────────────────────────────────────────

    def _build_ui(self):
        root = self.root
        PAD = dict(padx=12, pady=6)

        # Title
        tk.Label(root, text="🤖 Ollama Voice Assistant",
                 font=("Segoe UI", 18, "bold"),
                 bg="#1e1e2e", fg="#cdd6f4").pack(pady=(18, 4))

        # Status bar
        self.status_var = tk.StringVar(value="⏳ Loading models…")
        tk.Label(root, textvariable=self.status_var,
                 font=("Segoe UI", 10), bg="#1e1e2e", fg="#a6e3a1").pack()

        # Chat display
        frame = tk.Frame(root, bg="#1e1e2e")
        frame.pack(fill=tk.BOTH, expand=True, **PAD)

        self.chat_box = scrolledtext.ScrolledText(
            frame, wrap=tk.WORD, font=("Consolas", 11),
            bg="#181825", fg="#cdd6f4", insertbackground="white",
            borderwidth=0, relief="flat", state=tk.DISABLED
        )
        self.chat_box.pack(fill=tk.BOTH, expand=True)
        self.chat_box.tag_config("user",      foreground="#89b4fa")
        self.chat_box.tag_config("assistant", foreground="#a6e3a1")
        self.chat_box.tag_config("system",    foreground="#f38ba8")

        # Text input row
        input_frame = tk.Frame(root, bg="#1e1e2e")
        input_frame.pack(fill=tk.X, **PAD)

        self.text_input = tk.Entry(
            input_frame, font=("Segoe UI", 12),
            bg="#313244", fg="#cdd6f4", insertbackground="white",
            borderwidth=0, relief="flat"
        )
        self.text_input.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=8, padx=(0, 8))
        self.text_input.bind("<Return>", lambda e: self._send_text())

        send_btn = tk.Button(
            input_frame, text="Send ➤",
            font=("Segoe UI", 11, "bold"),
            bg="#89b4fa", fg="#1e1e2e", activebackground="#74c7ec",
            borderwidth=0, relief="flat", cursor="hand2",
            command=self._send_text
        )
        send_btn.pack(side=tk.LEFT, ipady=8, ipadx=12)

        # Record button
        self.record_btn = tk.Button(
            root, text="🎙️  Hold to Record",
            font=("Segoe UI", 13, "bold"),
            bg="#313244", fg="#cdd6f4",
            activebackground="#45475a",
            borderwidth=0, relief="flat", cursor="hand2",
            height=2
        )
        self.record_btn.pack(fill=tk.X, **PAD)
        self.record_btn.bind("<ButtonPress-1>",   self._start_recording)
        self.record_btn.bind("<ButtonRelease-1>", self._stop_recording)

        # Model selector + clear
        bottom = tk.Frame(root, bg="#1e1e2e")
        bottom.pack(fill=tk.X, padx=12, pady=(0, 12))

        tk.Label(bottom, text="Model:", bg="#1e1e2e",
                 fg="#bac2de", font=("Segoe UI", 10)).pack(side=tk.LEFT)

        self.model_var = tk.StringVar(value=OLLAMA_MODEL)
        model_entry = tk.Entry(bottom, textvariable=self.model_var,
                               font=("Segoe UI", 10), width=16,
                               bg="#313244", fg="#cdd6f4",
                               insertbackground="white",
                               borderwidth=0, relief="flat")
        model_entry.pack(side=tk.LEFT, padx=(4, 16), ipady=4)

        tk.Button(bottom, text="Clear Chat",
                  font=("Segoe UI", 10),
                  bg="#f38ba8", fg="#1e1e2e",
                  activebackground="#eba0ac",
                  borderwidth=0, relief="flat", cursor="hand2",
                  command=self._clear_chat).pack(side=tk.RIGHT)

    # ── Model loading ─────────────────────────────────────────────────────────

    def _load_models_async(self):
        threading.Thread(target=self._load_models, daemon=True).start()

    def _load_models(self):
        self.status_queue.put("⏳ Loading Whisper model…")
        try:
            self.whisper_model = WhisperModel(WHISPER_SIZE,
                                              device="cpu",
                                              compute_type="int8")
        except Exception as e:
            self.status_queue.put(f"❌ Whisper error: {e}")
            return

        self.status_queue.put("⏳ Loading TTS engine…")
        try:
            self.tts_engine = pyttsx3.init()
            self.tts_engine.setProperty("rate", 175)
        except Exception as e:
            self.status_queue.put(f"❌ TTS error: {e}")
            return

        self.status_queue.put("✅ Ready — type or hold the mic button!")

    def _poll_status(self):
        while not self.status_queue.empty():
            msg = self.status_queue.get_nowait()
            self.status_var.set(msg)
        self.root.after(200, self._poll_status)

    # ── Recording ─────────────────────────────────────────────────────────────

    def _start_recording(self, _event=None):
        if self.whisper_model is None:
            self._append_chat("system", "⚠️ Whisper not ready yet. Please wait.\n")
            return
        self.recording    = True
        self.audio_frames = []
        self.record_btn.config(bg="#f38ba8", fg="#1e1e2e",
                               text="🔴  Recording… (release to stop)")
        threading.Thread(target=self._record_audio, daemon=True).start()

    def _record_audio(self):
        def callback(indata, frames, time, status):
            if self.recording:
                self.audio_frames.append(indata.copy())

        with sd.InputStream(samplerate=SAMPLE_RATE, channels=CHANNELS,
                            dtype="float32", callback=callback):
            while self.recording:
                sd.sleep(100)

    def _stop_recording(self, _event=None):
        self.recording = False
        self.record_btn.config(bg="#313244", fg="#cdd6f4",
                               text="🎙️  Hold to Record")
        if self.audio_frames:
            threading.Thread(target=self._process_audio, daemon=True).start()

    def _process_audio(self):
        self.status_var.set("🔄 Transcribing…")
        try:
            audio = np.concatenate(self.audio_frames, axis=0).flatten()
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
                tmp_path = f.name
            sf.write(tmp_path, audio, SAMPLE_RATE)

            segments, _ = self.whisper_model.transcribe(tmp_path, language="en")
            text = " ".join(s.text for s in segments).strip()
            os.unlink(tmp_path)

            if text:
                self.root.after(0, lambda: self._append_chat("user", f"🎙️ {text}\n"))
                self._ask_ollama(text)
            else:
                self.status_var.set("⚠️ No speech detected. Try again.")
        except Exception as e:
            self.status_var.set(f"❌ Transcription error: {e}")

    # ── Text input ────────────────────────────────────────────────────────────

    def _send_text(self):
        text = self.text_input.get().strip()
        if not text:
            return
        self.text_input.delete(0, tk.END)
        self._append_chat("user", f"💬 {text}\n")
        threading.Thread(target=self._ask_ollama, args=(text,), daemon=True).start()

    # ── Ollama ────────────────────────────────────────────────────────────────

    def _ask_ollama(self, prompt: str):
        self.status_var.set("🤔 Thinking…")
        model = self.model_var.get().strip() or OLLAMA_MODEL
        try:
            resp = requests.post(OLLAMA_URL, json={
                "model":  model,
                "prompt": prompt,
                "stream": True
            }, stream=True, timeout=300)
            resp.raise_for_status()

            full_reply = ""
            self.root.after(0, lambda: self._append_chat("assistant", "🤖 "))

            for line in resp.iter_lines():
                if line:
                    chunk = json.loads(line)
                    token = chunk.get("response", "")
                    full_reply += token
                    self.root.after(0, lambda t=token: self._stream_token(t))
                    if chunk.get("done"):
                        break

            self.root.after(0, lambda: self._append_chat("assistant", "\n"))
            self.status_var.set("✅ Ready")
            self._speak(full_reply)

        except requests.exceptions.ConnectionError:
            msg = "❌ Cannot connect to Ollama. Is it running? (ollama serve)"
            self.root.after(0, lambda: self._append_chat("system", msg + "\n"))
            self.status_var.set(msg)
        except Exception as e:
            err_msg = f"❌ Error: {e}"
            self.root.after(0, lambda m=err_msg: self._append_chat("system", m + "\n"))
            self.status_var.set(err_msg)

    # ── TTS ───────────────────────────────────────────────────────────────────

    def _speak(self, text: str):
        if self.tts_engine is None:
            return
        def _run():
            try:
                self.tts_engine.say(text)
                self.tts_engine.runAndWait()
            except Exception:
                pass
        threading.Thread(target=_run, daemon=True).start()

    # ── Chat helpers ──────────────────────────────────────────────────────────

    def _append_chat(self, tag: str, text: str):
        self.chat_box.config(state=tk.NORMAL)
        self.chat_box.insert(tk.END, text, tag)
        self.chat_box.see(tk.END)
        self.chat_box.config(state=tk.DISABLED)

    def _stream_token(self, token: str):
        self.chat_box.config(state=tk.NORMAL)
        self.chat_box.insert(tk.END, token, "assistant")
        self.chat_box.see(tk.END)
        self.chat_box.config(state=tk.DISABLED)

    def _clear_chat(self):
        self.chat_box.config(state=tk.NORMAL)
        self.chat_box.delete("1.0", tk.END)
        self.chat_box.config(state=tk.DISABLED)


# ── Entry point ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    root = tk.Tk()
    app  = VoiceAssistant(root)
    root.mainloop()