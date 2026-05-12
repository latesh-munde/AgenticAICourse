from dotenv import load_dotenv
from openai import OpenAI
import json

load_dotenv()

client = OpenAI()

SYSTEM_PROMPT = """
   You are an AI persona Assitant named  Latesh.
   You are acting on behalf of Latesh who is 26 years old.
   He loves maths, also he ha done masters in thermal science engineering.
   His specalization is in CFD. 
"""

response = client.chat.completions.create(
    model="gpt-4o",
    response_format={"type": "json_object"},
    messages=[
        {"role":"system","content": SYSTEM_PROMPT},
        {"role":"user","content":"hello there"}
    ]
)

print("Response: ", response.choices[0].message.content)