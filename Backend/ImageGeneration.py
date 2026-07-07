import asyncio
from random import randint
from PIL import Image
import requests
from dotenv import get_key
import os
from  time import sleep


#funcion to open and display images based on given prompt
def open_images(prompt):
    folder_path = r"Data" #folder where images are stored
    prompt = prompt.replace(" ", "_") #Replace spaces in prompt with underscores

    #generateiing the filenames for the images
    Files = [f"{prompt}{i}.jpg" for i in range(1,5)]

    for jpg_file in Files:
        image_path = os.path.join(folder_path,jpg_file)

        try:
            #try for open and dispplay a images
            img = Image.open(image_path)
            print(f"Opening image: {image_path}")
            img.show()
            sleep(1) # pause 1 second before showing the second images 


        except IOError:
            print(f"Unable to open{image_path}")

# API detaisl for the Hugging Face stable Diffusion model
API_URL = "https://router.huggingface.co/hf-inference/models/stabilityai/stable-diffusion-xl-base-1.0"
headers = {"Authorization": f"Bearer {get_key('.env','HuggingFaceAPIKey')}"}


# Async function to send a query to a the Hugging face API
async def query(payload):
    response = await asyncio.to_thread(requests.post,API_URL,headers=headers,json=payload)
    return response.content

# generate the images and open images
async def generate_images(prompt:str):

    tasks = []

    for _ in range(4):
        payload = {
            "inputs":f"{prompt},quality=4k,sharpness=maximum, Ultra High details,high resolution , seed ={randint(0,1000000)}",
        }

        task = asyncio.create_task(query(payload))
        tasks.append(task)
    
    image_bytes_list = await asyncio.gather(*tasks)


    for i,image_bytes in enumerate(image_bytes_list):
        with open(fr"Data\{prompt.replace(' ','_')}{i+1}.jpg","wb") as f:
            f.write(image_bytes)


def GenerateImages(prompt:str):
    asyncio.run(generate_images(prompt))
    open_images(prompt)


while True:
    try:
        #Read the status and prompt from the data file 
        with open(r"Frontend\Files\imageGeneration.data","r") as f:
            Data: str = f.read()

        Prompt, Status = Data.split(",")

        #if the status indicates an images generating request
        if Status == "True":
            print("Generatiing Images...")
            ImageStatus = GenerateImages(prompt=Prompt)

            with open(r"Frontend\Files\ImagesGeneration.data","w") as f:
                f.write("False,False")
                break #Exits the loop after preprocessiing the request
        
        else:
            sleep(1) # Wait for  1 second before checking again



    except:
        pass