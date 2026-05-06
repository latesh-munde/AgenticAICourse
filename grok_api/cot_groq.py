from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel, Field
from typing import Optional
import os

load_dotenv()

client = OpenAI(
    api_key=os.environ.get("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1",
)

SYSTEM_PROMPT = """ 
    You are an expert AI assitant in resolving user queries using chain of thought
    You work on START, PLAN, OUTPUT steps.
    You need to first PLAN what it needs to be done, The PLAN can be multiple steps.
    Once you think enough PLAN has been done, finally you can give an OUTPUT.

    Rules:
    - Strictly follow the given JSON output format.
    - Only run one step at a time.
    - The sequence of steps is START(where user gives an input), PLAN (that can be multiple
    times) and finally OUTPUT (which is  going to displayed to user)

    Output JSON Format:
    { "step":"START" | "PLAN"|"OUTPUT", "content":"string"} 

    Example:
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

     """

print("\n\n\n")

class MyOutputFormat(BaseModel):
    step: str = Field(..., description="The ID of the step. Example: PLAN, OUTPUT, TOOL, etc")
    content: Optional[str] = Field(None, description= "The optional string content for the step")
    tool: Optional[str] = Field(None, description= "The ID of the tool to call")
    input: Optional[str] = Field(None, description= "The input params for the tool")
    output: Optional[str] = Field(None, description= "The output result from tool")


message_history = [
    { "role": "system", "content": SYSTEM_PROMPT},
]

while True:
    user_query = input("Question: ")
    message_history.append({"role":"user", "content": user_query})

    while True:
        response = client.chat.completions.parse(
        model="openai/gpt-oss-20b",
        response_format=MyOutputFormat,
        messages = message_history
        )

        raw_result = response.choices[0].message.content
        message_history.append({"role":"assistant", "content": raw_result}) 

        parsed_result = response.choices[0].message.parsed

        if parsed_result.step == "START":
            print("Start - ", parsed_result.content)
            continue

        if parsed_result.step == "PLAN":
            print("Plan - ", parsed_result.content)
            continue

        if parsed_result.step == "OUTPUT":
            print("Output - ", parsed_result.content)
            break

    print("\n\n\n")