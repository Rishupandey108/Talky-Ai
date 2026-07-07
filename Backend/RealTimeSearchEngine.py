from googlesearch import search
from groq import Groq
from json import load, dump
from bs4 import BeautifulSoup
from dotenv import dotenv_values
import datetime
import requests

env_vars      = dotenv_values(".env")
Username      = env_vars.get("Username", "User")
Assistantname = env_vars.get("Assistantname", "Priyavadini")
GroqAPIKey    = env_vars.get("GroqAPIKey")

client = Groq(api_key=GroqAPIKey)

useragent = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'

System = f"""You are {Assistantname}, an advanced AI assistant for {Username}.
You have access to real-time internet search results provided below.
Answer accurately using the search data. Be concise, clear and conversational.
Never say you don't have internet access. Never mention training cutoff dates."""

SystemChatBot = [
    {"role": "system", "content": System},
    {"role": "user",   "content": "Hi"},
    {"role": "assistant", "content": f"Hello! I'm {Assistantname}. How can I help you today?"},
]


def GoogleSearch(query):
    """Fetch top 5 Google results and return their titles + descriptions."""
    try:
        results = list(search(query, advanced=True, num_results=5))
        answer  = f"Search results for '{query}':\n[start]\n"
        for i in results:
            answer += f"Title: {i.title}\nDescription: {i.description}\n\n"
        answer += "[end]"
        return answer
    except Exception as e:
        # Fallback: scrape Google directly
        try:
            url  = f"https://www.google.com/search?q={query}"
            resp = requests.get(url, headers={"User-Agent": useragent}, timeout=8)
            soup = BeautifulSoup(resp.text, "html.parser")
            snippets = []
            for div in soup.find_all("div", class_=["BNeawe", "s3v9rd", "AP7Wnd"]):
                text = div.get_text(strip=True)
                if len(text) > 30:
                    snippets.append(text)
            combined = "\n".join(snippets[:6])
            return f"Search results for '{query}':\n[start]\n{combined}\n[end]"
        except Exception as e2:
            return f"Search results for '{query}':\n[start]\nCould not fetch results: {e2}\n[end]"


def Information():
    now = datetime.datetime.now()
    return (
        f"Current datetime: {now.strftime('%A, %d %B %Y, %I:%M %p')}\n"
        f"Day: {now.strftime('%A')}, Date: {now.strftime('%d %B %Y')}\n"
        f"Time: {now.strftime('%I:%M %p')}\n"
    )


def AnswerModifier(Answer):
    lines       = Answer.split("\n")
    non_empty   = [line for line in lines if line.strip()]
    return "\n".join(non_empty)


def RealtimeSearchEngine(prompt):
    global SystemChatBot

    # Load chat history
    try:
        with open(r"Data\ChatLog.json", "r") as f:
            messages = load(f)
    except (FileNotFoundError, ValueError):
        messages = []

    messages.append({"role": "user", "content": str(prompt)})

    # Fetch live search results
    search_data = GoogleSearch(prompt)

    # Build context
    context = SystemChatBot + [
        {"role": "system", "content": Information()},
        {"role": "system", "content": search_data},
    ] + messages

    completion = client.chat.completions.create(
        model="llama-3.3-70b-versatile",   # upgraded from 8b → 70b
        messages=context,
        temperature=0.6,
        max_tokens=1024,
        top_p=1,
        stream=True,
        stop=None,
    )

    Answer = ""
    for chunk in completion:
        if chunk.choices and chunk.choices[0].delta and chunk.choices[0].delta.content:
            Answer += chunk.choices[0].delta.content

    Answer = Answer.strip().replace("</s>", "")
    messages.append({"role": "assistant", "content": Answer})

    with open(r"Data\ChatLog.json", "w") as f:
        dump(messages, f, indent=4)

    return AnswerModifier(Answer)


if __name__ == "__main__":
    while True:
        prompt = input("Search > ")
        print(RealtimeSearchEngine(prompt))
