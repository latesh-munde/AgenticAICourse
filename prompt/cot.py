from dotenv import load_dotenv
from openai import OpenAI
import json

load_dotenv()

client = OpenAI()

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

message_history = [
    { "role": "system", "content": SYSTEM_PROMPT},
]

user_query = input("Question: ")
message_history.append({"role":"user", "content": user_query})

while True:
    response = client.chat.completions.create(
    model="gpt-4o",
    response_format={"type":"json_object"},
    messages = message_history
    )

    # raw_result look like below
    # {"step":"PLAN", "content":"The user is requesting a simple code to add two numbers."}
    raw_result = response.choices[0].message.content
    message_history.append({"role":"assistant", "content": raw_result}) 

    # parsed_result looks like below
    # {'step': 'PLAN', 'content': 'Determine the structure of a Python function to add two numbers.'}
    parsed_result = json.loads(raw_result)

    if parsed_result.get("step") == "START":
        print("Start - ", parsed_result.get("content"))
        continue

    if parsed_result.get("step") == "PLAN":
        print("Plan - ", parsed_result.get("content"))
        continue

    if parsed_result.get("step") == "OUTPUT":
        print("Output - ", parsed_result.get("content"))
        break

print("\n\n\n")