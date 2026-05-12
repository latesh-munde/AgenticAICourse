from dotenv import load_dotenv
import asyncio
import speech_recognition as sr
from openai import OpenAI
from openai.helpers import local_audio_player
from openai import AsyncOpenAI

load_dotenv()

client  = OpenAI()
async_client =AsyncOpenAI()

async def tts(speech: str):
     async with async_client.audio.speech.with_streaming_response.create(
        model="gpt-4o-mini-tts",
        voice="coral",
        input=speech,
        instructions="Speak in a cheerful and positive tone.",
        response_format="pcm",
    ) as response:
        await local_audio_player().play(response)

def main():
    r = sr.Recognizer() #speech to text

    with sr.Microphone() as source: # mic access
        r.adjust_for_ambient_noise(source) #cuts BG noise
        r.pause_threshold(2) # user pauses 2 seconds: start speech to text

        SYSTEM_PROMPT = """
                You are an expert voice agent. You are given the transcript of what user said using voice.
                You need to output as if you are voice agent and whatever you speak will be converted back to audio using AI and played back to user.
            """
        
        messages = [  {"role":"system", "content":SYSTEM_PROMPT }]


        while True:

            print("speak something...")
            audio = r.listen(source) #listens and gets audio

            print("preocessing audio...(STT)")
            stt = r.recognize_amazon(audio)

            print("you said:", stt)

            messages.append( {"role":"user", "content":stt})

            response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages
            )

            print(response.choices[0].message.content)
            asyncio.run(tts(response.choices[0].message.content)) 

main()




