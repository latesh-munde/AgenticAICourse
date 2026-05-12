from dotenv import load_dotenv
from openai import OpenAI
import requests
from pydantic import BaseModel, Field
from typing import Optional
import json
import asyncio
import speech_recognition as sr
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


def get_weather(city: str):
    url = f"https://wttr.in/{city.lower()}?format=%C+%t"
    response = requests.get(url)

    if response.status_code == 200:
        return f"The weather in {city} is {response.text}"
    
    return "Something went wrong"

available_tools = {
    "get_weather" : get_weather
}


SYSTEM_PROMPT = """ 
    You are an expert AI assitant in resolving user queries using chain of thought
    You work on START, PLAN, OUTPUT steps.
    You need to first PLAN what it needs to be done, The PLAN can be multiple steps.
    Once you think enough PLAN has been done, finally you can give an OUTPUT.
    You can also call a tool if required from the list of available tools.
    For every tool call wait for the observe step which is the output from the called tool

    Rules: 
    - Strictly follow the given JSON output format.
    - Only run one step at a time.
    - The sequence of steps is START(where user gives an input), PLAN (that can be multiple
    times) and finally OUTPUT (which is  going to displayed to user)

    Output JSON Format:
    { "step":"START" | "PLAN"| "TOOL" |"OUTPUT", "content":"string", "tool":"string", "input": "string"} 

    Available Tools:
    - get_weather(city:str): Takes city name as input string and returns the weather info about city.

    Example 1:
    START: Hey, can you solve 2 + 3 * 5 / 10
    PLAN: {"step":"PLAN", "content":"seems like user is intrested in maths problem"}
    PLAN: {"step":"PLAN", "content":"looking at problem, we should solve using BODMAS rule"}
    PLAN: {"step":"PLAN", "content":"yes, BODMAS is correct appraoch here"}
    PLAN: {"step":"PLAN", "content":"first we must multiply 3*5 which is 15"}
    PLAN: {"step":"PLAN", "content":"now new equation is 2+ 15/10"}
    PLAN: {"step":"PLAN", "content":"we must perform division now 15/10 = 1.5"}
    PLAN: {"step":"PLAN", "content":"now new equation is 2+ 1.5"}
    PLAN: {"step":"PLAN", "content":"finally addition is 3.5"}
    PLAN: {"step":"PLAN", "content":"finally left with solved answer 3.5"}
    OUTPUT: {"step":"OUTPUT", "content":"3.5"}

    Example 2:
    START: What is weahter of delhi?
    PLAN: {"step":"PLAN", "content":"seems like user is intrested in getting weather of delhi in india"}
    PLAN: {"step":"PLAN", "content":"let's see we have any available tool from the list of availble tools"}
    PLAN: {"step":"PLAN", "content":"great, we have get_weather tool available for this query"}
    PLAN: {"step":"PLAN", "content":"In need to call get_weather tool for delhi as input city"}
    PLAN: {"step":"TOOL", "tool":"get_weather, "input":"delhi"}
    PLAN: {"step":"OBSERVE", "tool":"get_weather, "output":"The temp of delhi is 20 C"}
    PLAN: {"step":"PLAN", "content":"Great, I got the weather info about delhi"}
    OUTPUT: {"step":"OUTPUT", "content":"The current weahter in delhi is 20 C with some cloudy sky"}

     """

# Enforcing structured output with pydantic
class MyOutputFormat(BaseModel):
    step: str = Field(..., description="The ID of the step. Example: PLAN, OUTPUT, TOOL, etc")
    content: Optional[str] = Field(None, description= "The optional string content for the step")
    tool: Optional[str] = Field(None, description= "The ID of the tool to call")
    input: Optional[str] = Field(None, description= "The input params for the tool")

message_history = [
    { "role": "system", "content": SYSTEM_PROMPT},
]

r = sr.Recognizer() #speech to text
with sr.Microphone() as source: # mic access
    r.adjust_for_ambient_noise(source) #cuts BG noise
    r.pause_threshold(2) # user pauses 2 seconds: start speech to text

    while True:
        print("speak something...")
        audio = r.listen(source) #listens and gets audio

        print("preocessing audio...(STT)")
        
        user_query = r.recognize_amazon(audio)
        message_history.append({"role":"user", "content": user_query})

        while True:
            response = client.chat.completions.parse(
            model="gpt-4.1",
            response_format=MyOutputFormat,
            messages = message_history
            )

            raw_result = response.choices[0].message.content
            message_history.append({"role":"assistant", "content": raw_result}) 

            parsed_result = response.choices[0].message.parsed

            if parsed_result.step == "START":
                print("Start - ", parsed_result.content)
                continue

            if parsed_result.step == "TOOL":
                tool_to_call = parsed_result.tool
                tool_input = parsed_result.input
                print(f"Tool - { tool_to_call}({tool_input})")
                
                tool_response = available_tools[tool_to_call](tool_input)
                message_history.append({ "role":"developer", "content": json.dumps(
                    {"step":"OBSERVE", "tool": tool_to_call, "input": tool_input, "output": tool_response}
                )})
                continue

            if parsed_result.step == "PLAN":
                print("Plan - ", parsed_result.content)
                continue

            if parsed_result.step == "OUTPUT":
                print("Output - ", parsed_result.content)
                asyncio.run(tts(response.choices[0].message.content)) 
                break

