# 🎙️ Ollama Voice Assistant

A fully **offline**, **local** AI-powered voice assistant built with Python. It runs entirely on your own machine — no internet required, no API keys, no data sent to the cloud. Speak into your microphone, get an intelligent response, and hear it read back to you — all powered by [Ollama](https://ollama.com).

---

## ✨ Features

- 🎙️ **Speech-to-Text** — Record your voice using the built-in microphone; transcribed locally using OpenAI Whisper (via `faster-whisper`)
- 🤖 **AI Responses** — Powered by any Ollama model running locally on your machine (e.g. `llama3`, `phi3:mini`, `mistral`)
- 🔊 **Text-to-Speech** — Responses are spoken aloud using Windows SAPI voices via `pyttsx3`
- 💬 **Text Input** — Type your message instead of speaking at any time
- 🖥️ **Desktop GUI** — Clean, dark-themed graphical interface built with `tkinter`
- 🔄 **Streaming Responses** — AI replies stream word-by-word in real time
- 🔌 **100% Offline** — Everything runs locally; no data ever leaves your machine

---

## 🧠 How It Works

```
You speak
    ↓
Microphone captures audio (sounddevice)
    ↓
Audio saved as temporary .wav file
    ↓
Whisper transcribes speech → text (faster-whisper)
    ↓
Text sent to Ollama local API (http://localhost:11434)
    ↓
Ollama streams AI response token by token
    ↓
Response displayed in chat window (tkinter)
    ↓
Response read aloud via Windows TTS (pyttsx3)
```

---

## 🛠️ Tech Stack

| Component        | Library           | Purpose                          |
|------------------|-------------------|----------------------------------|
| GUI              | `tkinter`         | Desktop window and chat interface |
| Speech → Text    | `faster-whisper`  | Offline voice transcription      |
| AI Brain         | `Ollama`          | Local large language model       |
| Text → Speech    | `pyttsx3`         | Windows SAPI voice output        |
| Audio Recording  | `sounddevice`     | Microphone capture               |
| Audio File I/O   | `soundfile`       | Save/read `.wav` files           |
| HTTP Client      | `requests`        | Communicate with Ollama API      |

---

## ⚙️ Requirements

- **OS:** Windows 10 / 11
- **Python:** 3.9 or higher (tested on 3.14)
- **RAM:** At least 8 GB free (more for larger models)
- **Ollama:** Installed and running locally
- **Microphone:** Required for voice input

---

## 📦 Installation

### 1. Install Ollama

Download and install Ollama from [https://ollama.com](https://ollama.com).

Then pull a model — `llama3` is recommended to start:

```powershell
ollama pull llama3
```

Ollama will start automatically in the background after installation. You can verify it is running by visiting `http://localhost:11434` in your browser.

### 2. Install Python Dependencies

Open PowerShell and run:

```powershell
pip install faster-whisper pyttsx3 sounddevice soundfile numpy requests
```

### 3. Download the App

Save `voice_assistant.py` to a folder on your machine, for example:

```
D:\ai_assestance\voice_assistant.py
```

---

## 🚀 Running the App

### Step 1 — Make sure Ollama is running

Ollama runs automatically in the background after installation. If it is not running, open PowerShell and type:

```powershell
ollama serve
```

> If you see `bind: Only one usage of each socket address`, Ollama is already running — that is fine, no action needed.

### Step 2 — Launch the app

```powershell
cd D:\ai_assestance
python voice_assistant.py
```

The app window will open. Wait a few seconds for the status bar to show:

```
✅ Ready — type or hold the mic button!
```

---

## 🎮 How to Use

### 🎙️ Voice Input
1. **Hold** the `🎙️ Hold to Record` button
2. **Speak** your message clearly
3. **Release** the button
4. Wait for transcription → the AI will respond automatically

### 💬 Text Input
1. Click the text field at the bottom
2. Type your message
3. Press **Enter** or click **Send ➤**

### 🔄 Switching Models
- At the bottom of the window, find the **Model:** field
- Type the exact model name (e.g. `llama3`, `phi3:mini`, `mistral`)
- The name must match exactly what `ollama list` shows

### 🗑️ Clear Chat
- Click the **Clear Chat** button (bottom right) to reset the conversation

---

## ⚙️ Configuration

You can change default settings at the top of `voice_assistant.py`:

```python
OLLAMA_MODEL = "llama3"    # Default model to use
SAMPLE_RATE  = 16000       # Audio sample rate (Hz)
CHANNELS     = 1           # Mono audio
WHISPER_SIZE = "base"      # Whisper model size: tiny | base | small | medium | large
```

### Whisper Model Sizes

| Size   | Speed   | Accuracy | RAM Usage |
|--------|---------|----------|-----------|
| tiny   | Fastest | Lower    | ~400 MB   |
| base   | Fast    | Good     | ~600 MB   |
| small  | Medium  | Better   | ~1.2 GB   |
| medium | Slow    | High     | ~2.5 GB   |
| large  | Slowest | Best     | ~5 GB     |

> For most use cases, `base` is the best balance of speed and accuracy.

---

## 🧩 Recommended Ollama Models

| Model         | Size    | Best For                        |
|---------------|---------|---------------------------------|
| `llama3`      | ~4 GB   | General purpose, very capable   |
| `phi3:mini`   | ~2.3 GB | Fast responses, low RAM usage   |
| `mistral`     | ~4 GB   | Great at instruction following  |
| `gemma3:1b`   | ~815 MB | Ultra-lightweight, fastest      |

Check all available models at [https://ollama.com/library](https://ollama.com/library).

---

## 🔧 Troubleshooting

### ❌ `500 Internal Server Error`
- Run `ollama list` and make sure the model name in the app matches **exactly**
- Try the model in terminal first: `ollama run llama3`
- Make sure you have enough free RAM for the model

### ❌ `Read timed out`
- The model is taking too long to respond — this is common on first load for large models
- Wait 30–60 seconds and try again
- Switch to a smaller model like `phi3:mini`

### ❌ `Cannot connect to Ollama`
- Make sure Ollama is running: open PowerShell and type `ollama serve`
- If you see `bind: Only one usage of each socket address`, Ollama is already running — no action needed

### ❌ `Whisper not ready yet`
- The app is still loading the speech model on startup — wait for the status bar to show ✅ Ready

### ❌ No audio recorded / mic not working
- Check that your microphone is connected and set as the default recording device in Windows Sound Settings

---

## 📁 Project Structure

```
ai_assestance/
│
├── voice_assistant.py     # Main application file
└── README.md              # This file
```

---

## 📄 License

This project is open source and free to use for personal and educational purposes.

---

## 🙏 Credits

- [Ollama](https://ollama.com) — Local LLM runtime
- [faster-whisper](https://github.com/SYSTRAN/faster-whisper) — Efficient Whisper transcription
- [Meta LLaMA 3](https://ai.meta.com/llama/) — Default AI model
- [pyttsx3](https://pyttsx3.readthedocs.io) — Text-to-speech engine