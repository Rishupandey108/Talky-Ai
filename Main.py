import re as _re

def _strip_prefix(text: str, prefix: str) -> str:
    """Remove prefix keyword and any surrounding parentheses from DMM output.
    e.g. 'general (how are you?)' -> 'how are you?'
         'general how are you?'   -> 'how are you?'
    """
    text = text.strip()
    if text.lower().startswith(prefix.lower()):
        text = text[len(prefix):].strip()
    # strip wrapping parens
    if text.startswith('(') and text.endswith(')'):
        text = text[1:-1].strip()
    return text

from Frontend.Gui import (
    GraphicalUserInterface,
    SetAssistantStatus,
    ShowTextToScreen,
    TempDirectoryPath,
    SetMicrophoneStatus,
    AnswerModfier,
    QueryModifier,
    GetMicrophoneStatus,
    GetAssistantStatus)
from Backend.Model import FirstLayerDMM
from Backend.RealTimeSearchEngine import RealtimeSearchEngine
from Backend.Automation import Automation
from Backend.SpeechToText import SpeechRecognition
from Backend.Chatbot import ChatBot
from Backend.TextToSpeech import TextToSpeech
from dotenv import dotenv_values
from asyncio import run
from time import sleep
import subprocess
import threading
import json
import os

# Try to play startup sound safely
try:
    from playsound import playsound
    _has_playsound = True
except ImportError:
    _has_playsound = False

env_vars     = dotenv_values(".env")
Username      = env_vars.get("Username", "User")
Assistantname = env_vars.get("Assistantname", "Priyavadini")

DefaultMessage = f'''{Username}: Hello {Assistantname}, how are you?
{Assistantname}: Welcome {Username}! I am doing great. I can search the web, open apps, play music, control your system, take screenshots, manage files, set reminders, check weather, calculate, translate, and much more. How may I help you?'''

subprocesses = []

# ── All routable function prefixes ───────────────────────────────────────────
Functions = [
    "open", "close",
    "play", "play local", "pause music", "stop music",
    "google search", "youtube search", "search and open", "browse", "open url",
    "system",
    "take screenshot", "screenshot",
    "type", "click", "scroll up", "scroll down",
    "press key", "hotkey",
    "copy", "paste", "clipboard",
    "create file", "read file", "delete file", "rename file", "open file", "list files",
    "system info", "battery status", "wifi status", "cpu usage", "ram usage", "disk usage",
    "content",
    "reminder", "set alarm",
    "wikipedia",
    "calculate",
    "weather",
    "translate",
    "note",
    "news",
    "email",
    "speed test",
    "generate",
]

# ── Chat log helpers ──────────────────────────────────────────────────────────
def ShowDefaultChatIfNoChats():
    with open(r'Data\ChatLog.json', "r", encoding='utf-8') as File:
        if len(File.read()) < 5:
            with open(TempDirectoryPath('Database.data'), 'w', encoding='utf-8') as file:
                file.write("")
            with open(TempDirectoryPath('Responses.data'), 'w', encoding='utf-8') as file:
                file.write(DefaultMessage)

def ReadChatLogJson():
    with open(r'Data\ChatLog.json', 'r', encoding='utf-8') as file:
        return json.load(file)

def ChatLogIntegration():
    json_data = ReadChatLogJson()
    formatted = ""
    for entry in json_data:
        if entry["role"] == "user":
            formatted += f"User:{entry['content']}\n"
        elif entry["role"] == "assistant":
            formatted += f"Assistant:{entry['content']}\n"
    formatted = formatted.replace("User", Username + " ")
    formatted = formatted.replace("Assistant", Assistantname + " ")
    with open(TempDirectoryPath('Database.data'), 'w', encoding='utf-8') as file:
        file.write(AnswerModfier(formatted))

def ShowChatOnGui():
    with open(TempDirectoryPath('Database.data'), "r", encoding='utf-8') as File:
        Data = File.read()
    if len(str(Data)) > 0:
        lines = Data.split('\n')
        result = '\n'.join(lines)
        with open(TempDirectoryPath('Responses.data'), "w", encoding='utf-8') as File:
            File.write(result)

def InitialExecution():
    SetMicrophoneStatus("False")
    ShowTextToScreen(" ")
    ShowDefaultChatIfNoChats()
    ChatLogIntegration()
    ShowChatOnGui()

InitialExecution()

# ── Main processing loop ──────────────────────────────────────────────────────
def MainExecution():
    # Startup chime
    startup_wav = r"Frontend\Graphics\staudio.wav"
    if _has_playsound and os.path.exists(startup_wav):
        try:
            playsound(startup_wav)
        except:
            pass

    TaskExecution      = False
    ImageExecution     = False
    ImageGenerationQuery = ""

    SetAssistantStatus("Listening...")
    Query    = SpeechRecognition()
    ShowTextToScreen(f"{Username}: {Query}")
    SetAssistantStatus("Thinking...")
    Decision = FirstLayerDMM(Query)

    print(f"\n[Decision] {Decision}\n")

    # Flags for general / realtime
    G = any(i.startswith("general") for i in Decision)
    R = any(i.startswith("realtime") for i in Decision)

    MergedQuery = " and ".join(
        [" ".join(i.split()[1:]) for i in Decision if i.startswith("general") or i.startswith("realtime")]
    )

    # ── Collect automation results to speak ──────────────────────────────────
    AutomationResults = []

    # Image generation
    for q in Decision:
        if q.startswith("generate "):
            ImageGenerationQuery = q
            ImageExecution = True

    # Task automation
    for q in Decision:
        if not TaskExecution:
            if any(q.startswith(func) for func in Functions):
                results = run(Automation(list(Decision)))
                if results:
                    AutomationResults.extend([r for r in results if r and isinstance(r, str)])
                TaskExecution = True

    # Speak automation results (e.g. weather, battery, system info, Wikipedia…)
    if AutomationResults:
        combined = " ".join(AutomationResults)
        ShowTextToScreen(f"{Assistantname}: {combined}")
        SetAssistantStatus("Answering...")
        TextToSpeech(combined)

    # Image generation subprocess
    if ImageExecution:
        with open(r"Frontend\Files\ImageGenerationQuery.data", "w") as file:
            file.write(f"{ImageGenerationQuery},True")
        try:
            p1 = subprocess.Popen(
                ['python', r'Backend\ImageGeneration.py'],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                stdin=subprocess.PIPE, shell=False
            )
            subprocesses.append(p1)
        except Exception as e:
            print(f"Error starting ImageGeneration.py: {e}")

    # ── Realtime or General answer ────────────────────────────────────────────
    if G and R or R:
        SetAssistantStatus("Searching...")
        clean_merged = _strip_prefix(MergedQuery, "")
        Answer = RealtimeSearchEngine(QueryModifier(clean_merged))
        ShowTextToScreen(f"{Assistantname}: {Answer}")
        SetAssistantStatus("Answering...")
        TextToSpeech(Answer)
        return True

    elif G:
        for q in Decision:
            if q.startswith("general"):
                SetAssistantStatus("Thinking...")
                QueryFinal = _strip_prefix(q, "general")
                Answer = ChatBot(QueryModifier(QueryFinal))
                ShowTextToScreen(f"{Assistantname}: {Answer}")
                SetAssistantStatus("Answering...")
                TextToSpeech(Answer)
                return True

    elif not TaskExecution:
        # Fallback — treat as general
        SetAssistantStatus("Thinking...")
        Answer = ChatBot(QueryModifier(Query))
        ShowTextToScreen(f"{Assistantname}: {Answer}")
        SetAssistantStatus("Answering...")
        TextToSpeech(Answer)
        return True

    # Handle exit
    for q in Decision:
        if q.strip() == "exit":
            Answer = ChatBot(QueryModifier("Okay, Goodbye!"))
            ShowTextToScreen(f"{Assistantname}: {Answer}")
            SetAssistantStatus("Goodbye!")
            TextToSpeech(Answer)
            os._exit(0)

# ── Threads ───────────────────────────────────────────────────────────────────
def FirstThread():
    while True:
        CurrentStatus = GetMicrophoneStatus()
        if CurrentStatus == "True":
            MainExecution()
        else:
            AIstatus = GetAssistantStatus()
            if "Available..." not in AIstatus:
                SetAssistantStatus("Available...")
            else:
                sleep(0.1)

def SecondThread():
    GraphicalUserInterface()

if __name__ == "__main__":
    thread2 = threading.Thread(target=FirstThread, daemon=True)
    thread2.start()
    SecondThread()