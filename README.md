# Talky AI

So I built this because I was honestly tired of switching between 10 different apps just to get simple things done. I wanted something I could just *talk to* — and it would handle the rest. That's basically what Talky AI is.

It's a voice-controlled AI assistant that runs on your desktop. You talk, it listens, understands what you want, and does it. Simple as that.

---

## What it can do

Honestly the list got longer than I expected while building this:

- **Talk back to you** — full speech-to-text and text-to-speech, so actual conversations
- **Answer questions** — general knowledge, coding help, math, advice, anything really
- **Real-time search** — if something needs live info (news, weather, prices), it searches the web
- **Open/close apps** — just say "open chrome" or "close notepad"
- **Play music** — searches and plays on YouTube, or plays local files
- **System control** — volume, mute, shutdown, restart, lock, sleep
- **Take screenshots**
- **Type and click** — literally controls your mouse and keyboard
- **File operations** — create, read, delete, rename files, list folders
- **System info** — battery, CPU, RAM, disk, wifi
- **Set reminders and alarms**
- **Wikipedia search**
- **Calculator**
- **Weather** for any city
- **Translate** text to any language
- **Save notes**
- **Today's news headlines**
- **Internet speed test**
- **Generate AI images**
- **Write content** — letters, essays, emails, code — and opens it in Notepad

It also supports Hinglish naturally, so you don't have to force yourself to speak in formal English.

---

## How it works

There are two layers running behind the scenes:

**Decision layer (Model.py)** — Uses Cohere's API to figure out *what you're asking for*. It doesn't answer anything, just classifies your query into one of the action types (open app, search, general question, etc.). This is what makes the routing so clean.

**Response layer (Chatbot.py)** — Uses Groq + LLaMA 3.3 70B for actual answers. Handles the conversation, remembers chat history, knows current date/time.

The frontend is built with PyQt5 — it's a proper GUI, not just a terminal window. There's a mic button, status display, and the chat shows up on screen as the conversation goes.

The whole thing is multi-threaded — one thread handles the GUI so it stays responsive, and the other runs the main assistant loop.

---

## Project structure

```
Talky AI/
├── Main.py                  # Entry point, main loop, threading
├── Requirement.txt          # All dependencies
├── .env                     # API keys + your name + assistant name
├── Backend/
│   ├── Model.py             # Decision-making model (Cohere)
│   ├── Chatbot.py           # Conversational AI (Groq + LLaMA)
│   ├── Automation.py        # All the actual actions
│   ├── RealTimeSearchEngine.py  # Web search
│   ├── SpeechToText.py      # Mic input
│   ├── TextToSpeech.py      # Voice output (edge-tts)
│   └── ImageGeneration.py   # AI image gen
├── Frontend/
│   ├── Gui.py               # PyQt5 interface
│   ├── Graphics/            # UI assets, startup sound
│   └── Files/               # Temp files used by the GUI
└── Data/
    ├── ChatLog.json         # Conversation history
    └── Voice.html           # Used for TTS playback
```

---

## Setup

**1. Clone or download the project**

**2. Install dependencies**
```bash
pip install -r Requirement.txt
```

**3. Create a `.env` file** in the root folder with:
```
Username=YourName
Assistantname=Priyavadini
GroqAPIKey=your_groq_api_key
CohereAPIKey=your_cohere_api_key
HuggingFaceAPIKey=your_huggingface_key
```

Get your keys from:
- Groq: https://console.groq.com
- Cohere: https://dashboard.cohere.com
- HuggingFace: https://huggingface.co/settings/tokens

**4. Run it**
```bash
python Main.py
```

---

## Dependencies

The main ones worth knowing about:

| Library | What it's used for |
|---|---|
| `groq` | LLM for conversations |
| `cohere` | Decision-making model |
| `PyQt5` | GUI |
| `edge-tts` | Text to speech |
| `selenium` | Web automation/browsing |
| `pyautogui` | Mouse/keyboard control |
| `pywhatkit` | YouTube playback |
| `psutil` | System info |
| `mtranslate` | Translation |
| `wikipedia` | Wikipedia search |
| `pygame` | Audio playback |

Full list is in `Requirement.txt`.

---

## Notes

- The assistant name is **Priyavadini** by default but you can change it in `.env`
- Chat history is saved in `Data/ChatLog.json` — deleting it clears the memory
- If you don't have a mic, the app won't crash but voice input obviously won't work
- Image generation runs as a separate subprocess so it doesn't freeze the main UI
- The `.env` file is not included — you need to create your own with your API keys

---

## Why I made this

Wanted to learn how to connect multiple AI APIs together into something actually useful. Ended up going deeper than planned — added automation, GUI, speech, the works. It's not perfect but it does what I needed it to do. Maybe it'll be useful to someone else too.
