import cohere
from rich import print
from dotenv import dotenv_values

env_vars = dotenv_values(".env")
CohereAPIKey = env_vars.get("CohereAPIKey")

co = cohere.Client(api_key=CohereAPIKey)

# ─── All functions the AI can route to ───────────────────────────────────────
funcs = [
    "exit", "general", "realtime",
    # App control
    "open", "close",
    # Media
    "play", "pause music", "stop music", "play local",
    # Web
    "google search", "youtube search", "youtube play",
    "open url", "search and open", "browse",
    # Image
    "generate image",
    # System control
    "system",
    "take screenshot", "screenshot",
    "type", "click", "scroll up", "scroll down",
    "press key", "hotkey",
    "copy", "paste", "clipboard",
    # Files
    "create file", "read file", "delete file", "rename file",
    "open file", "list files",
    # System info
    "system info", "battery status", "wifi status",
    "cpu usage", "ram usage", "disk usage",
    # Content writing
    "content",
    # Reminders
    "reminder", "set alarm",
    # Wikipedia
    "wikipedia",
    # Math / calculator
    "calculate",
    # Weather
    "weather",
    # Translate
    "translate",
    # Notes
    "note",
    # News
    "news",
    # Email draft
    "email",
    # Speed test
    "speed test",
]

messages = []

preamble = """
You are an extremely accurate Decision-Making Model. Your only job is to classify the user's query into one or more of the following action types.
YOU MUST NEVER ANSWER the query — only classify it.

──────────────────────────────────────────────────────────────────────
CLASSIFICATION RULES:
──────────────────────────────────────────────────────────────────────

CONVERSATIONAL / KNOWLEDGE:
→ 'general query'   — answered by an LLM: facts, math, history, advice, opinions, coding help, casual chat, time/date questions, etc. Example: 'general how are you?', 'general what is python?'
→ 'realtime query'  — needs live internet: latest news, current stock prices, today's weather, live scores, trending topics, recent events. Example: 'realtime who is prime minister of india', 'realtime latest iphone price'

APP CONTROL:
→ 'open (app or website name)'  — open an app or website. Multiple: 'open chrome, open spotify'
→ 'close (app name)'            — close an app. Multiple: 'close chrome, close notepad'

MEDIA:
→ 'play (song/video name)'      — play on YouTube via pywhatkit
→ 'play local (filename)'       — play a local mp3/wav file from the computer
→ 'pause music'                 — pause currently playing music
→ 'stop music'                  — stop music

WEB BROWSING:
→ 'google search (query)'       — open Google with that search
→ 'youtube search (query)'      — open YouTube search results
→ 'open url (url)'              — open a specific URL in the browser
→ 'search and open (query)'     — search Google and automatically open the best result
→ 'browse (query)'              — intelligent web search: search, read and summarize results

IMAGE GENERATION:
→ 'generate image (prompt)'     — generate an AI image

SYSTEM CONTROL:
→ 'system (task)'               — mute, unmute, volume up, volume down, sleep, restart, shutdown, lock
→ 'take screenshot'             — capture the full screen
→ 'type (text)'                 — type text at the current cursor position
→ 'click (x,y or description)'  — click at screen position
→ 'scroll up'                   — scroll up
→ 'scroll down'                 — scroll down
→ 'press key (key name)'        — press a keyboard key like enter, tab, backspace, escape
→ 'hotkey (key combo)'          — press a keyboard shortcut like ctrl+c, alt+f4, win+d

CLIPBOARD:
→ 'copy'                        — copy selected text to clipboard
→ 'paste'                       — paste clipboard content
→ 'clipboard (text)'            — set clipboard to specific text

FILE OPERATIONS:
→ 'create file (path, content)' — create a new file with content
→ 'read file (path)'            — read and display file contents
→ 'delete file (path)'          — delete a file
→ 'rename file (old, new)'      — rename a file
→ 'open file (path)'            — open a file with its default program
→ 'list files (folder path)'    — list all files in a folder

SYSTEM INFORMATION:
→ 'system info'                 — show full system info (OS, CPU, RAM, disk, battery)
→ 'battery status'              — show battery percentage and charging status
→ 'wifi status'                 — show wifi/internet connection info
→ 'cpu usage'                   — show CPU usage percentage
→ 'ram usage'                   — show RAM usage
→ 'disk usage'                  — show disk space info

CONTENT WRITING:
→ 'content (topic)'             — write and open in Notepad: letters, essays, poems, code, emails, applications, etc.

REMINDERS & ALARMS:
→ 'reminder (time message)'     — set a reminder e.g. 'reminder 5 minutes drink water'
→ 'set alarm (time)'            — set an alarm for a specific time

WIKIPEDIA:
→ 'wikipedia (topic)'           — search Wikipedia for a summary

CALCULATOR:
→ 'calculate (expression)'      — evaluate a math expression like '25 * 4 + 10'

WEATHER:
→ 'weather (city name)'         — get current weather for a city

TRANSLATION:
→ 'translate (text to language)' — translate text to a language

NOTES:
→ 'note (content)'              — save a quick note to notes.txt

NEWS:
→ 'news'                        — get today's top news headlines

EMAIL:
→ 'email (details)'             — draft an email content

SPEED TEST:
→ 'speed test'                  — test internet speed

EXIT:
→ 'exit'                        — if user says goodbye, bye, exit, quit, close assistant

──────────────────────────────────────────────────────────────────────
IMPORTANT RULES:
──────────────────────────────────────────────────────────────────────
★ Separate multiple actions with commas.
★ For unknown tasks, use 'general (query)'.
★ Never answer — only classify.
★ If user says 'search X and open it', use 'search and open X'.
★ If user says 'play X on YouTube', use 'play X'.
★ If user says 'look up X', use 'realtime X' or 'wikipedia X'.

EXAMPLES:
- "open youtube and search cats" → 'open youtube, youtube search cats'
- "play Kesariya song" → 'play Kesariya'
- "take a screenshot and tell me what's on the screen" → 'take screenshot, general what is on the screen'
- "type hello world in notepad" → 'open notepad, type hello world'
- "what is 45 times 67" → 'calculate 45 * 67'
- "set a reminder in 10 minutes to drink water" → 'reminder 10 minutes drink water'
- "open google and search for python tutorials" → 'search and open python tutorials'
- "what is the weather in delhi" → 'weather delhi'
- "tell me today's news" → 'news'
- "check my battery" → 'battery status'
- "increase volume" → 'system volume up'
- "search wikipedia for mahatma gandhi" → 'wikipedia mahatma gandhi'
- "translate hello to hindi" → 'translate hello to hindi'
- "what files are in my downloads folder" → 'list files C:/Users/Downloads'
"""

ChatHistory = [
    {"role": "user", "message": "how are you?"},
    {"role": "Chatbot", "message": "general how are you?"},
    {"role": "user", "message": "what is python programming?"},
    {"role": "Chatbot", "message": "general what is python programming?"},
    {"role": "user", "message": "who is the prime minister of india?"},
    {"role": "Chatbot", "message": "realtime who is the prime minister of india?"},
    {"role": "user", "message": "open chrome and tell me about mahatma gandhi."},
    {"role": "Chatbot", "message": "open chrome, general tell me about mahatma gandhi."},
    {"role": "user", "message": "search and open python tutorials"},
    {"role": "Chatbot", "message": "search and open python tutorials"},
    {"role": "user", "message": "play Kesariya song"},
    {"role": "Chatbot", "message": "play Kesariya"},
    {"role": "user", "message": "take a screenshot"},
    {"role": "Chatbot", "message": "take screenshot"},
    {"role": "user", "message": "type hello world in notepad"},
    {"role": "Chatbot", "message": "open notepad, type hello world"},
    {"role": "user", "message": "check my battery"},
    {"role": "Chatbot", "message": "battery status"},
    {"role": "user", "message": "what is today's weather in delhi"},
    {"role": "Chatbot", "message": "weather delhi"},
    {"role": "user", "message": "remind me in 5 minutes to drink water"},
    {"role": "Chatbot", "message": "reminder 5 minutes drink water"},
    {"role": "user", "message": "search wikipedia for quantum physics"},
    {"role": "Chatbot", "message": "wikipedia quantum physics"},
    {"role": "user", "message": "what is 25 multiplied by 48"},
    {"role": "Chatbot", "message": "calculate 25 * 48"},
    {"role": "user", "message": "tell me today's news"},
    {"role": "Chatbot", "message": "news"},
    {"role": "user", "message": "increase the volume"},
    {"role": "Chatbot", "message": "system volume up"},
    {"role": "user", "message": "open notepad and write a poem about nature"},
    {"role": "Chatbot", "message": "open notepad, content poem about nature"},
    {"role": "user", "message": "what files are in downloads folder"},
    {"role": "Chatbot", "message": "list files C:/Users/Downloads"},
    {"role": "user", "message": "translate hello to hindi"},
    {"role": "Chatbot", "message": "translate hello to hindi"},
    {"role": "user", "message": "test my internet speed"},
    {"role": "Chatbot", "message": "speed test"},
    {"role": "user", "message": "bye priyavadini"},
    {"role": "Chatbot", "message": "exit"},
]


def _clean_query(task: str) -> str:
    """Strip surrounding parentheses that the model sometimes adds."""
    # e.g.  'general (how are you?)' → 'general how are you?'
    import re as _re
    return _re.sub(r'^(\w[\w ]*?)\s*\((.+)\)\s*$',
                   lambda m: m.group(1) + ' ' + m.group(2),
                   task.strip())


def FirstLayerDMM(prompt: str = "test"):
    messages.append({"role": "user", "content": f"{prompt}"})

    stream = co.chat_stream(
        model='command-a-03-2025',
        message=prompt,
        temperature=0.4,
        chat_history=ChatHistory,
        prompt_truncation='OFF',
        connectors=[],
        preamble=preamble
    )

    response = ""
    for event in stream:
        if event.event_type == "text-generation":
            response += event.text

    response = response.replace("\n", "")
    response = response.split(",")
    response = [_clean_query(i) for i in response]   # strip parens

    temp = []
    for task in response:
        for func in funcs:
            if task.startswith(func):
                temp.append(task)
                break

    response = temp

    # Fallback: if nothing matched or model confused, treat as general
    if not response:
        return [f"general {prompt}"]

    return response


if __name__ == "__main__":
    while True:
        print(FirstLayerDMM(input(">>> ")))