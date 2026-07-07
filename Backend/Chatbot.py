from groq import Groq
from json import load, dump
import datetime
from dotenv import dotenv_values

env_vars = dotenv_values(".env")
Username      = env_vars.get("Username", "User")
Assistantname = env_vars.get("Assistantname", "Priyavadini")
GroqAPIKey    = env_vars.get("GroqAPIKey")

if not GroqAPIKey:
    raise ValueError("GroqAPIKey not found in .env file.")

client = Groq(api_key=GroqAPIKey)

Messages = []

System = f"""You are {Assistantname}, an advanced, highly intelligent AI personal assistant for {Username}.

You can do ANYTHING the user asks — answer questions, help with code, write stories, explain concepts, give advice, plan trips, solve math, suggest movies, translate, joke, motivate, and much more.

Your personality:
- Warm, smart, helpful, and conversational
- Concise but thorough — give complete answers without being verbose
- Proactive — suggest follow-ups when relevant
- Supportive and encouraging

Rules:
- Answer in the same language the user speaks (Hindi, English, or mixed Hinglish — whatever feels natural)
- Never refuse general knowledge questions
- Never mention your training data cutoff
- Keep responses focused and useful
- You are aware of the current date and time (provided below in every message)
- You have tools: web search, open apps, play music, control system, take screenshots, type text, manage files, set reminders, check weather, calculate, translate, and browse the internet
"""

SystemChatBot = [{"role": "system", "content": System}]


def RealtimeInformation():
    now = datetime.datetime.now()
    return (
        f"Current date and time: {now.strftime('%A, %d %B %Y, %I:%M %p')}\n"
        f"Day: {now.strftime('%A')}\n"
    )


def AnswerModifier(Answer):
    lines = Answer.split('\n')
    non_empty = [line for line in lines if line.strip()]
    return '\n'.join(non_empty)


def ChatBot(Query):
    try:
        with open(r"Data\ChatLog.json", "r") as f:
            Messages = load(f)
    except (FileNotFoundError, ValueError):
        Messages = []

    Messages.append({"role": "user", "content": str(Query)})

    completion = client.chat.completions.create(
        model="llama-3.3-70b-versatile",   # Upgraded to the smartest available model
        messages=SystemChatBot + [{"role": "system", "content": RealtimeInformation()}] + Messages,
        max_tokens=2048,
        temperature=0.7,
        top_p=1,
        stream=True,
        stop=None,
    )

    Answer = ""
    for chunk in completion:
        if chunk.choices and chunk.choices[0].delta and chunk.choices[0].delta.content:
            Answer += chunk.choices[0].delta.content

    Answer = Answer.replace("</s>", "").strip()
    Messages.append({"role": "assistant", "content": Answer})

    with open(r"Data\ChatLog.json", "w") as f:
        dump(Messages, f, indent=4)

    return AnswerModifier(Answer)


if __name__ == "__main__":
    while True:
        user_input = input("You: ").strip()
        if user_input:
            print(f"Priyavadini: {ChatBot(user_input)}")