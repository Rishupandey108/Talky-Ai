from AppOpener import close, open as appopen
from webbrowser import open as webopen
from pywhatkit import search, playonyt
from dotenv import dotenv_values
from bs4 import BeautifulSoup
from rich import print
from groq import Groq
import pyautogui
import pyperclip
import psutil
import webbrowser
import subprocess
import keyboard
import asyncio
import datetime
import platform
import threading
import wikipedia
import requests
import time
import json
import math
import os
import re

# ─── Environment ─────────────────────────────────────────────────────────────
env_vars = dotenv_values(".env")
GroqAPIKey = env_vars.get("GroqAPIKey")
Username    = env_vars.get("Username", "User")

client = Groq(api_key=GroqAPIKey)

useragent = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML,like Gecko) Chrome/120.0.0.0 Safari/537.36'

classes = [
    "zCubwf","hgKElc","LTKOO sY7ric","Z0LcW","gsrt vk_bk FzvWSb YwPhnf","pclqee",
    "tw-Data-text tw-text-small tw-ta","IZ6rdc","O5uR6d LTKOO","vlzY6d",
    "webanswers-webanswers_table__webanswers-table","dDoNo ikb4Bb gsrt","sXLaOe",
    "LWkfKe","VQF4g","qv3Wpe","kno-rdesc","SPZz6b",
]

# Content-writer bot
messages_content = []
SystemChatBot = [{"role": "system", "content": f"Hello, I am {Username}. You're a content writer. Write content like letters, codes, applications, essays, notes, songs, poems etc."}]

# ─── Safety Guard ─────────────────────────────────────────────────────────────
BLOCKED_KEYWORDS = [
    "rm -rf", "format c:", "del /f /s /q c:\\", "shutdown /f",
    "taskkill /f /im", "reg delete", "netsh firewall",
    "hack", "exploit", "malware", "virus", "ransomware",
    "keylog", "steal", "crack password",
]

def IsSafe(command: str) -> bool:
    low = command.lower()
    for kw in BLOCKED_KEYWORDS:
        if kw in low:
            print(f"[red]⛔ Blocked harmful command: '{command}'[/red]")
            return False
    return True

# ─── Google Search + Scrape ───────────────────────────────────────────────────
def GoogleSearch(Topic):
    search(Topic)
    return True

def SearchAndOpen(query):
    """Search Google and automatically open the best result."""
    try:
        url = f"https://www.google.com/search?q={query}"
        headers = {"User-Agent": useragent}
        response = requests.get(url, headers=headers, timeout=8)
        soup = BeautifulSoup(response.text, 'html.parser')
        links = soup.find_all('a', {'jsname': 'UWckNb'})
        if links:
            best = links[0].get('href')
            webopen(best)
            return f"Opened: {best}"
        else:
            webopen(f"https://www.google.com/search?q={query}")
            return f"Searched Google for: {query}"
    except Exception as e:
        webopen(f"https://www.google.com/search?q={query}")
        return f"Opened Google search for: {query}"

def BrowseAndSummarize(query):
    """Search Google, scrape top result and summarize with AI."""
    try:
        url = f"https://www.google.com/search?q={query}"
        headers = {"User-Agent": useragent}
        response = requests.get(url, headers=headers, timeout=8)
        soup = BeautifulSoup(response.text, 'html.parser')

        # Try to grab featured snippet or first organic result text
        snippets = []
        for cls in classes:
            els = soup.find_all(class_=cls)
            for el in els:
                text = el.get_text(strip=True)
                if text and len(text) > 20:
                    snippets.append(text)

        if not snippets:
            # fallback: grab all paragraph text
            for p in soup.find_all('p'):
                t = p.get_text(strip=True)
                if len(t) > 30:
                    snippets.append(t)

        combined = " ".join(snippets[:5])[:1500]
        if not combined:
            return f"I searched for '{query}' but couldn't extract content. Try asking me to open Google."

        # Summarize with AI
        completion = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {"role": "system", "content": "Summarize the following web content concisely in 3-5 sentences for a voice assistant response."},
                {"role": "user", "content": f"Web content about '{query}': {combined}"}
            ],
            max_tokens=300,
            temperature=0.5,
        )
        return completion.choices[0].message.content.strip()
    except Exception as e:
        return f"I couldn't browse that right now. Error: {e}"

# ─── YouTube ──────────────────────────────────────────────────────────────────
def YouTubeSearch(Topic):
    url = f"https://www.youtube.com/results?search_query={Topic}"
    webbrowser.open(url)
    return True

def PlayYoutube(query):
    playonyt(query)
    return True

# ─── Local Music Player ───────────────────────────────────────────────────────
import pygame as pg

def PlayLocalMusic(filename):
    """Play a local music file by name (searches common music folders)."""
    search_dirs = [
        os.path.expanduser("~\\Music"),
        os.path.expanduser("~\\Downloads"),
        os.path.expanduser("~\\Desktop"),
        "C:\\Users\\Public\\Music",
        "D:\\Music",
        r"Data",
    ]
    # Try exact path first
    if os.path.isfile(filename):
        try:
            pg.mixer.init()
            pg.mixer.music.load(filename)
            pg.mixer.music.play()
            return f"Playing: {filename}"
        except Exception as e:
            return f"Could not play: {e}"

    # Search in folders
    for folder in search_dirs:
        if os.path.isdir(folder):
            for root, _, files in os.walk(folder):
                for f in files:
                    if filename.lower() in f.lower() and f.endswith(('.mp3', '.wav', '.ogg', '.m4a')):
                        full = os.path.join(root, f)
                        try:
                            pg.mixer.init()
                            pg.mixer.music.load(full)
                            pg.mixer.music.play()
                            return f"Playing: {f}"
                        except Exception as e:
                            return f"Found '{f}' but error: {e}"

    # If not found locally, play on YouTube
    PlayYoutube(filename)
    return f"Not found locally, playing '{filename}' on YouTube instead."

def PauseMusic():
    try:
        pg.mixer.music.pause()
        return "Music paused."
    except:
        keyboard.press_and_release("media play pause")
        return "Paused."

def StopMusic():
    try:
        pg.mixer.music.stop()
        pg.mixer.quit()
        return "Music stopped."
    except:
        keyboard.press_and_release("media stop")
        return "Stopped."

# ─── Open URL ─────────────────────────────────────────────────────────────────
def OpenUrl(url):
    if not url.startswith("http"):
        url = "https://" + url
    webopen(url)
    return f"Opened: {url}"

# ─── App Open / Close ─────────────────────────────────────────────────────────
def OpenApp(app, sess=requests.session()):
    try:
        appopen(app, match_closest=True, output=True, throw_error=True)
        return True
    except:
        def extract_links(html):
            if html is None:
                return []
            soup = BeautifulSoup(html, 'html.parser')
            links = soup.find_all('a', {'jsname': 'UWckNb'})
            return [link.get('href') for link in links]

        def search_google(query):
            url = f"https://www.google.com/search?q={query}"
            headers = {"User-Agent": useragent}
            try:
                response = sess.get(url, headers=headers, timeout=8)
                return response.text if response.status_code == 200 else None
            except:
                return None

        html = search_google(app)
        if html:
            link = extract_links(html)
            if link:
                for l in link:
                    webopen(l)
            else:
                webopen(f"{app}.com")
        else:
            webopen(f"https://www.google.com/search?q={app}")
        return True

def CloseApp(app):
    if "chrome" in app.lower():
        pass
    else:
        try:
            close(app, match_closest=True, output=True, throw_error=True)
            return True
        except:
            return False

# ─── System Control (Volume/Media/Power) ─────────────────────────────────────
def System(command):
    cmd = command.lower().strip()
    if cmd == "mute":
        keyboard.press_and_release("volume mute")
    elif cmd == "unmute":
        keyboard.press_and_release("volume mute")
    elif "volume up" in cmd:
        for _ in range(5):
            keyboard.press_and_release("volume up")
    elif "volume down" in cmd:
        for _ in range(5):
            keyboard.press_and_release("volume down")
    elif cmd == "lock":
        os.system("rundll32.exe user32.dll,LockWorkStation")
    elif cmd == "sleep":
        os.system("rundll32.exe powrprof.dll,SetSuspendState 0,1,0")
    elif cmd == "restart":
        os.system("shutdown /r /t 5")
    elif cmd == "shutdown":
        os.system("shutdown /s /t 5")
    return True

# ─── Screenshot ───────────────────────────────────────────────────────────────
def TakeScreenshot():
    try:
        ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        path = os.path.join(os.path.expanduser("~"), "Desktop", f"screenshot_{ts}.png")
        screenshot = pyautogui.screenshot()
        screenshot.save(path)
        return f"Screenshot saved to Desktop: screenshot_{ts}.png"
    except Exception as e:
        return f"Screenshot failed: {e}"

# ─── Mouse & Keyboard ─────────────────────────────────────────────────────────
def TypeText(text):
    """Type text at the current cursor position."""
    try:
        time.sleep(0.5)
        pyautogui.typewrite(text, interval=0.04)
        return f"Typed: {text}"
    except Exception as e:
        # fallback using keyboard
        try:
            keyboard.write(text, delay=0.04)
            return f"Typed: {text}"
        except:
            return f"Type failed: {e}"

def ClickAt(target):
    """Click at screen coordinates or center of screen."""
    try:
        if "," in str(target):
            parts = str(target).split(",")
            x, y = int(parts[0].strip()), int(parts[1].strip())
        else:
            x, y = pyautogui.size()
            x, y = x // 2, y // 2
        pyautogui.click(x, y)
        return f"Clicked at ({x}, {y})"
    except Exception as e:
        return f"Click failed: {e}"

def ScrollPage(direction="down", amount=3):
    try:
        if "down" in str(direction).lower():
            pyautogui.scroll(-amount * 100)
        else:
            pyautogui.scroll(amount * 100)
        return f"Scrolled {direction}"
    except Exception as e:
        return f"Scroll failed: {e}"

def PressKey(key):
    try:
        keyboard.press_and_release(key.strip())
        return f"Pressed: {key}"
    except Exception as e:
        return f"Key press failed: {e}"

def HotKey(combo):
    try:
        keys = [k.strip() for k in combo.split("+")]
        keyboard.send("+".join(keys))
        return f"Hotkey: {combo}"
    except Exception as e:
        return f"Hotkey failed: {e}"

# ─── Clipboard ────────────────────────────────────────────────────────────────
def CopyClipboard():
    keyboard.press_and_release("ctrl+c")
    time.sleep(0.3)
    text = pyperclip.paste()
    return f"Copied: {text[:100]}"

def PasteClipboard():
    keyboard.press_and_release("ctrl+v")
    return "Pasted from clipboard."

def SetClipboard(text):
    pyperclip.copy(text)
    return f"Clipboard set to: {text[:80]}"

# ─── File Operations ─────────────────────────────────────────────────────────
def CreateFile(args):
    """Create a file: args = 'filepath | content'"""
    try:
        if "|" in args:
            parts = args.split("|", 1)
            filepath = parts[0].strip()
            content = parts[1].strip()
        else:
            filepath = args.strip()
            content = ""
        os.makedirs(os.path.dirname(filepath), exist_ok=True) if os.path.dirname(filepath) else None
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        return f"File created: {filepath}"
    except Exception as e:
        return f"File create failed: {e}"

def ReadFile(filepath):
    try:
        filepath = filepath.strip()
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
        return content[:1000] if len(content) > 1000 else content
    except Exception as e:
        return f"Could not read file: {e}"

def DeleteFile(filepath):
    try:
        filepath = filepath.strip()
        if not IsSafe(filepath):
            return "Blocked for safety."
        os.remove(filepath)
        return f"Deleted: {filepath}"
    except Exception as e:
        return f"Delete failed: {e}"

def RenameFile(args):
    try:
        parts = args.split("|")
        old, new = parts[0].strip(), parts[1].strip()
        os.rename(old, new)
        return f"Renamed '{old}' to '{new}'"
    except Exception as e:
        return f"Rename failed: {e}"

def OpenFile(filepath):
    try:
        os.startfile(filepath.strip())
        return f"Opened: {filepath}"
    except Exception as e:
        return f"Could not open file: {e}"

def ListFiles(folder):
    try:
        folder = folder.strip() or os.getcwd()
        items = os.listdir(folder)
        result = f"Files in {folder}:\n" + "\n".join(items[:30])
        return result
    except Exception as e:
        return f"Could not list files: {e}"

# ─── System Info ─────────────────────────────────────────────────────────────
def GetSystemInfo():
    try:
        cpu  = psutil.cpu_percent(interval=1)
        ram  = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        bat  = psutil.sensors_battery()
        uname = platform.uname()

        info = f"""System Info:
  OS       : {uname.system} {uname.release}
  Machine  : {uname.machine}
  CPU Usage: {cpu}%
  RAM      : {ram.used / 1e9:.1f} GB used / {ram.total / 1e9:.1f} GB total ({ram.percent}%)
  Disk     : {disk.used / 1e9:.1f} GB used / {disk.total / 1e9:.1f} GB total ({disk.percent}%)"""

        if bat:
            charging = "charging" if bat.power_plugged else "not charging"
            info += f"\n  Battery  : {bat.percent:.0f}% ({charging})"
        return info
    except Exception as e:
        return f"System info error: {e}"

def GetBatteryStatus():
    try:
        bat = psutil.sensors_battery()
        if bat:
            status = "charging" if bat.power_plugged else "not charging"
            return f"Battery is at {bat.percent:.0f}% and is {status}."
        return "No battery detected (desktop PC)."
    except Exception as e:
        return f"Battery check failed: {e}"

def GetCpuUsage():
    cpu = psutil.cpu_percent(interval=1)
    return f"CPU usage is {cpu}%."

def GetRamUsage():
    ram = psutil.virtual_memory()
    return f"RAM: {ram.used / 1e9:.1f} GB used out of {ram.total / 1e9:.1f} GB ({ram.percent}% used)."

def GetDiskUsage():
    disk = psutil.disk_usage('/')
    return f"Disk: {disk.used / 1e9:.1f} GB used, {disk.free / 1e9:.1f} GB free, {disk.percent}% used."

def GetWifiStatus():
    try:
        response = requests.get("https://api.ipify.org?format=json", timeout=5)
        ip = response.json()["ip"]
        return f"Connected to the internet. Your public IP: {ip}"
    except:
        return "No internet connection detected."

# ─── Content Writer ───────────────────────────────────────────────────────────
def Content(Topic):
    def OpenNotepad(File):
        subprocess.Popen(['notepad.exe', File])

    def ContentWriterAI(prompt):
        messages_content.append({"role": "user", "content": prompt})
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=SystemChatBot + messages_content,
            max_tokens=2048,
            temperature=0.7,
            stream=True,
        )
        answer = ""
        for chunk in completion:
            if chunk.choices[0].delta.content:
                answer += chunk.choices[0].delta.content
        answer = answer.replace("</s>", "")
        messages_content.append({"role": "assistant", "content": answer})
        return answer

    clean_topic = Topic.replace("Content", "").strip()
    content_text = ContentWriterAI(clean_topic)
    safe_name = re.sub(r'[^\w\s-]', '', clean_topic).strip().replace(' ', '_')[:40]
    filepath = rf"Data\{safe_name}.txt"
    with open(filepath, "w", encoding="utf-8") as file:
        file.write(content_text)
    OpenNotepad(filepath)
    return True

# ─── Reminders ────────────────────────────────────────────────────────────────
def SetReminder(args):
    """args: '5 minutes drink water' or '10 seconds take medicine'"""
    from Backend.TextToSpeech import TextToSpeech

    args = args.strip()
    seconds = 0
    msg = args

    match = re.search(r'(\d+)\s*(second|minute|hour|sec|min|hr)s?', args, re.IGNORECASE)
    if match:
        val  = int(match.group(1))
        unit = match.group(2).lower()
        if unit in ("second", "sec"):
            seconds = val
        elif unit in ("minute", "min"):
            seconds = val * 60
        elif unit in ("hour", "hr"):
            seconds = val * 3600

        msg = args[match.end():].strip()
        if not msg:
            msg = "Your reminder is here!"

    elif ":" in args:
        # Specific time e.g. "9:30 PM meeting"
        try:
            parts = args.split()
            target_time = datetime.datetime.strptime(parts[0] + " " + (parts[1] if len(parts) > 1 and parts[1].upper() in ("AM", "PM") else ""), "%I:%M %p" if len(parts) > 1 and parts[1].upper() in ("AM", "PM") else "%H:%M")
            now = datetime.datetime.now()
            target = now.replace(hour=target_time.hour, minute=target_time.minute, second=0)
            if target < now:
                target += datetime.timedelta(days=1)
            seconds = int((target - now).total_seconds())
            msg = " ".join(parts[2:]) if len(parts) > 2 else "Reminder!"
        except:
            seconds = 60
            msg = args

    def _remind():
        time.sleep(seconds)
        try:
            from plyer import notification
            notification.notify(
                title="⏰ Priyavadini Reminder",
                message=msg,
                timeout=10,
            )
        except:
            pass
        try:
            TextToSpeech(f"Reminder: {msg}")
        except:
            pass

    t = threading.Thread(target=_remind, daemon=True)
    t.start()
    mins = seconds // 60
    secs = seconds % 60
    time_str = f"{mins} minute{'s' if mins != 1 else ''}" if mins > 0 else f"{secs} second{'s' if secs != 1 else ''}"
    return f"Reminder set! I'll remind you in {time_str}: {msg}"

# ─── Wikipedia ────────────────────────────────────────────────────────────────
def WikipediaSearch(query):
    try:
        wikipedia.set_lang("en")
        summary = wikipedia.summary(query, sentences=4, auto_suggest=True)
        return summary
    except wikipedia.exceptions.DisambiguationError as e:
        try:
            summary = wikipedia.summary(e.options[0], sentences=4)
            return summary
        except:
            return f"Multiple results found for '{query}'. Please be more specific."
    except Exception as e:
        return f"Wikipedia search failed: {e}"

# ─── Calculator ───────────────────────────────────────────────────────────────
def Calculate(expression):
    try:
        # Safe eval — only math operations
        safe_expr = re.sub(r'[^0-9+\-*/().% ]', '', expression)
        result = eval(safe_expr, {"__builtins__": {}}, {
            "sqrt": math.sqrt, "pow": math.pow, "pi": math.pi,
            "sin": math.sin, "cos": math.cos, "tan": math.tan,
            "log": math.log, "abs": abs, "round": round,
        })
        return f"{expression} = {result}"
    except Exception as e:
        return f"Calculation failed: {e}"

# ─── Weather ──────────────────────────────────────────────────────────────────
def GetWeather(city):
    try:
        url = f"https://wttr.in/{city.strip()}?format=3"
        resp = requests.get(url, timeout=8)
        if resp.status_code == 200:
            return resp.text.strip()
        return f"Could not get weather for {city}."
    except Exception as e:
        return f"Weather check failed: {e}"

# ─── Translation ──────────────────────────────────────────────────────────────
def TranslateText(args):
    """args: 'hello to hindi'"""
    try:
        import mtranslate as mt
        if " to " in args.lower():
            parts = args.lower().rsplit(" to ", 1)
            text, lang = parts[0].strip(), parts[1].strip()
        else:
            return "Please say: translate [text] to [language]"
        translated = mt.translate(text, lang, "auto")
        return f"Translation: {translated}"
    except Exception as e:
        return f"Translation failed: {e}"

# ─── Notes ────────────────────────────────────────────────────────────────────
def SaveNote(content):
    try:
        notes_path = r"Data\notes.txt"
        ts = datetime.datetime.now().strftime("[%Y-%m-%d %H:%M]")
        with open(notes_path, "a", encoding="utf-8") as f:
            f.write(f"\n{ts} {content}\n")
        return f"Note saved: {content}"
    except Exception as e:
        return f"Note failed: {e}"

# ─── News ─────────────────────────────────────────────────────────────────────
def GetNews():
    try:
        url = "https://newsapi.org/v2/top-headlines?country=in&pageSize=5&apiKey=demo"
        # fallback to scraping Google News
        url = "https://news.google.com/rss?hl=en-IN&gl=IN&ceid=IN:en"
        resp = requests.get(url, timeout=8, headers={"User-Agent": useragent})
        soup = BeautifulSoup(resp.text, 'xml')
        items = soup.find_all('item')[:5]
        headlines = [f"{i+1}. {item.find('title').text}" for i, item in enumerate(items)]
        return "Today's top headlines:\n" + "\n".join(headlines)
    except Exception as e:
        # fallback with browser
        webopen("https://news.google.com")
        return "Opening Google News for you."

# ─── Speed Test ───────────────────────────────────────────────────────────────
def SpeedTest():
    try:
        import speedtest
        st = speedtest.Speedtest()
        st.get_best_server()
        download = st.download() / 1e6
        upload   = st.upload()   / 1e6
        return f"Internet speed — Download: {download:.1f} Mbps, Upload: {upload:.1f} Mbps"
    except Exception as e:
        return f"Speed test failed: {e}"

# ─── Email Draft ──────────────────────────────────────────────────────────────
def DraftEmail(details):
    try:
        completion = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {"role": "system", "content": "You are a professional email writer. Write a complete, polite email based on the given details."},
                {"role": "user", "content": details}
            ],
            max_tokens=512,
            temperature=0.7,
        )
        email_text = completion.choices[0].message.content.strip()
        filepath = r"Data\email_draft.txt"
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(email_text)
        subprocess.Popen(['notepad.exe', filepath])
        return "Email drafted and opened in Notepad!"
    except Exception as e:
        return f"Email draft failed: {e}"

# ─── Master Dispatcher ────────────────────────────────────────────────────────
async def TranslateAndExecute(commands: list[str]):
    funcs_list = []

    for command in commands:
        # Safety check
        if not IsSafe(command):
            yield "Blocked: Harmful command detected."
            continue

        c = command.strip()

        if c.startswith("open "):
            extra = c.removeprefix("open ").strip()
            if extra in ("it", "file", ""):
                continue
            fun = asyncio.to_thread(OpenApp, extra)
            funcs_list.append(fun)

        elif c.startswith("close "):
            fun = asyncio.to_thread(CloseApp, c.removeprefix("close ").strip())
            funcs_list.append(fun)

        elif c.startswith("play local "):
            fun = asyncio.to_thread(PlayLocalMusic, c.removeprefix("play local ").strip())
            funcs_list.append(fun)

        elif c.startswith("play "):
            fun = asyncio.to_thread(PlayYoutube, c.removeprefix("play ").strip())
            funcs_list.append(fun)

        elif c in ("pause music",):
            fun = asyncio.to_thread(PauseMusic)
            funcs_list.append(fun)

        elif c in ("stop music",):
            fun = asyncio.to_thread(StopMusic)
            funcs_list.append(fun)

        elif c.startswith("google search "):
            fun = asyncio.to_thread(GoogleSearch, c.removeprefix("google search ").strip())
            funcs_list.append(fun)

        elif c.startswith("youtube search "):
            fun = asyncio.to_thread(YouTubeSearch, c.removeprefix("youtube search ").strip())
            funcs_list.append(fun)

        elif c.startswith("search and open "):
            fun = asyncio.to_thread(SearchAndOpen, c.removeprefix("search and open ").strip())
            funcs_list.append(fun)

        elif c.startswith("browse "):
            result = await asyncio.to_thread(BrowseAndSummarize, c.removeprefix("browse ").strip())
            yield result

        elif c.startswith("open url "):
            fun = asyncio.to_thread(OpenUrl, c.removeprefix("open url ").strip())
            funcs_list.append(fun)

        elif c.startswith("content "):
            fun = asyncio.to_thread(Content, c.removeprefix("content ").strip())
            funcs_list.append(fun)

        elif c.startswith("system "):
            fun = asyncio.to_thread(System, c.removeprefix("system ").strip())
            funcs_list.append(fun)

        elif c in ("take screenshot", "screenshot"):
            result = await asyncio.to_thread(TakeScreenshot)
            yield result

        elif c.startswith("type "):
            result = await asyncio.to_thread(TypeText, c.removeprefix("type ").strip())
            yield result

        elif c.startswith("click "):
            result = await asyncio.to_thread(ClickAt, c.removeprefix("click ").strip())
            yield result

        elif c in ("scroll down",):
            result = await asyncio.to_thread(ScrollPage, "down")
            yield result

        elif c in ("scroll up",):
            result = await asyncio.to_thread(ScrollPage, "up")
            yield result

        elif c.startswith("press key "):
            result = await asyncio.to_thread(PressKey, c.removeprefix("press key ").strip())
            yield result

        elif c.startswith("hotkey "):
            result = await asyncio.to_thread(HotKey, c.removeprefix("hotkey ").strip())
            yield result

        elif c in ("copy",):
            result = await asyncio.to_thread(CopyClipboard)
            yield result

        elif c in ("paste",):
            result = await asyncio.to_thread(PasteClipboard)
            yield result

        elif c.startswith("clipboard "):
            result = await asyncio.to_thread(SetClipboard, c.removeprefix("clipboard ").strip())
            yield result

        elif c.startswith("create file "):
            result = await asyncio.to_thread(CreateFile, c.removeprefix("create file ").strip())
            yield result

        elif c.startswith("read file "):
            result = await asyncio.to_thread(ReadFile, c.removeprefix("read file ").strip())
            yield result

        elif c.startswith("delete file "):
            result = await asyncio.to_thread(DeleteFile, c.removeprefix("delete file ").strip())
            yield result

        elif c.startswith("rename file "):
            result = await asyncio.to_thread(RenameFile, c.removeprefix("rename file ").strip())
            yield result

        elif c.startswith("open file "):
            result = await asyncio.to_thread(OpenFile, c.removeprefix("open file ").strip())
            yield result

        elif c.startswith("list files "):
            result = await asyncio.to_thread(ListFiles, c.removeprefix("list files ").strip())
            yield result

        elif c in ("system info",):
            result = await asyncio.to_thread(GetSystemInfo)
            yield result

        elif c in ("battery status",):
            result = await asyncio.to_thread(GetBatteryStatus)
            yield result

        elif c in ("cpu usage",):
            result = await asyncio.to_thread(GetCpuUsage)
            yield result

        elif c in ("ram usage",):
            result = await asyncio.to_thread(GetRamUsage)
            yield result

        elif c in ("disk usage",):
            result = await asyncio.to_thread(GetDiskUsage)
            yield result

        elif c in ("wifi status",):
            result = await asyncio.to_thread(GetWifiStatus)
            yield result

        elif c.startswith("reminder "):
            result = await asyncio.to_thread(SetReminder, c.removeprefix("reminder ").strip())
            yield result

        elif c.startswith("set alarm "):
            result = await asyncio.to_thread(SetReminder, c.removeprefix("set alarm ").strip())
            yield result

        elif c.startswith("wikipedia "):
            result = await asyncio.to_thread(WikipediaSearch, c.removeprefix("wikipedia ").strip())
            yield result

        elif c.startswith("calculate "):
            result = await asyncio.to_thread(Calculate, c.removeprefix("calculate ").strip())
            yield result

        elif c.startswith("weather "):
            result = await asyncio.to_thread(GetWeather, c.removeprefix("weather ").strip())
            yield result

        elif c.startswith("translate "):
            result = await asyncio.to_thread(TranslateText, c.removeprefix("translate ").strip())
            yield result

        elif c.startswith("note "):
            result = await asyncio.to_thread(SaveNote, c.removeprefix("note ").strip())
            yield result

        elif c in ("news",):
            result = await asyncio.to_thread(GetNews)
            yield result

        elif c.startswith("email "):
            result = await asyncio.to_thread(DraftEmail, c.removeprefix("email ").strip())
            yield result

        elif c in ("speed test",):
            result = await asyncio.to_thread(SpeedTest)
            yield result

        elif c.startswith("generate "):
            pass  # handled by ImageGeneration subprocess

        elif c.startswith("general ") or c.startswith("realtime ") or c == "exit":
            pass

        else:
            print(f"[yellow]⚠ No handler for: {command}[/yellow]")

    if funcs_list:
        results = await asyncio.gather(*funcs_list)
        for result in results:
            yield result


async def Automation(commands: list[str]):
    results = []
    async for result in TranslateAndExecute(commands):
        if result and isinstance(result, str):
            results.append(result)
    return results


if __name__ == "__main__":
    asyncio.run(Automation(["system info"]))
