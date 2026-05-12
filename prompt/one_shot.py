from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(api_key="AIzaSyA52DcJah5UV5kJpKMl8DLwKj2AFL69myY",
                base_url="https://generativelanguage.googleapis.com/v1beta/")

SYSTEM_PROMPT = """ you should answer only maths related questions, 
 if other thing asked say sorry """

response = client.chat.completions.create(
    model="gemini-2.5-flash-lite",
    messages=[
        {"role":"system", "content": SYSTEM_PROMPT},
        {"role":"user", "content":"tell about some history of pi and e"}
    ]
)

print(response.choices[0].message.content)