import pygame #import pygame library handling auto playback
import random # for randoming choice 
import asyncio # for asynchronious opration 
import edge_tts #provide function to convert text to voice 
import os #os for file path handling
from dotenv import dotenv_values # for reading the .env from the environment

#access of .env from the environment 
env_vars = dotenv_values(".env")
#it's take the assistantvoice from the .env 
AssistantVoice = env_vars.get("AssistantVoice")

#asynchronious convert text to audio
async def TextToAudioFile(text) ->None:
    file_path = r"Data\speech.mp3"


    if os.path.exists(file_path):
        os.remove(file_path)


    communcate = edge_tts.Communicate(text,AssistantVoice,pitch='+5Hz',rate='+13%') #edge_tts will convert text into audio
    await communcate.save(r'Data\speech.mp3')

#function to manage the text to speech
def TTS(Text,func=lambda r=None:True):
    while True:
        try:

            asyncio.run(TextToAudioFile(Text))

            #mixer playback audio file
            pygame.mixer.init()

            pygame.mixer.music.load(r"Data\speech.mp3")
            pygame.mixer.music.play()


            while pygame.mixer.music.get_busy():
                if func() == False:
                    break
                pygame.time.Clock().tick(10)

            return True
        
        except Exception as e:
            print(f"Error in TTS:{e}")

        finally:
            try:

                func(False)
                pygame.mixer.music.stop()
                pygame.mixer.quit()

            except Exception as e:
                print(f"Error in finnaly blockL:{e}")

def TextToSpeech(Text,func=lambda r=None:True):
    Data = str(Text).split(".")

    responses = [
        "The rest of the result has been printed to the chat screen, kindly check it out sir.",
        "The rest of the text is now on the chat screen, sir, please check it.",
        "You can see the rest of the text on the chat screen, sir.",
        "The remaining part of the text is now on the chat screen, sir.",
        "Sir, you'll find more text on the chat screen for you to see.",
        "The rest of the answer is now on the chat screen, sir.",
        "Sir, please look at the chat screen, the rest of the answer is there.",
        "You'll find the complete answer on the chat screen, sir.",
        "The next part of the text is on the chat screen, sir.",
        "Sir, please check the chat screen for more information.",
        "There's more text on the chat screen for you, sir.",
        "Sir, take a look at the chat screen for additional text.",
        "You'll find more to read on the chat screen, sir.",
        "Sir, check the chat screen for the rest of the text.",
        "The chat screen has the rest of the text, sir.",
        "There's more to see on the chat screen, sir, please look.",
        "Sir, the chat screen holds the continuation of the text.",
        "You'll find the complete answer on the chat screen, kindly check it out sir.",
        "Please review the chat screen for the rest of the text, sir.",
        "Sir, look at the chat screen for the complete answer."
    ]

    if len(Data)>4 and len(Text)>= 250:
        TTS(" ".join(Text.split(".")[0:2]) +"."+random.choice(responses),func)

    else:
        TTS(Text,func)


if __name__ =="__main__":
    while True:

        TextToSpeech(input("Enter the text: "))  #for taking long text into small text 
        # for all text speech we can acces direct TTS()

