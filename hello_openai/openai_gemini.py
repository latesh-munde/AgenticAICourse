from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(api_key="AIzaSyA52DcJah5UV5kJpKMl8DLwKj2AFL69myY",
                base_url="https://generativelanguage.googleapis.com/v1beta/")

response = client.chat.completions.create(
    model="gemini-2.5-flash-lite",
    messages=[
        {"role":"user", "content":"tell me joke"}
    ]
)

print(response.choices[0].message.content)