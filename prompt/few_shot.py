from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(api_key="AIzaSyA52DcJah5UV5kJpKMl8DLwKj2AFL69myY",
                base_url="https://generativelanguage.googleapis.com/v1beta/")

SYSTEM_PROMPT = """ you should answer only coding related questions, 
   if other things asked say sorry

   Rule:
   - strictly follow the json format

   Output format:
   {{
   "code":"string" or null,
   "isCodingQuestion": boolean
   }}
  
   Examples:
   Q: can you explain a + b whole square
   A: {{
   "code":null,
   "isCodingQuestion": false
   }}

   Q: write code to add 2 numbers
   A:  {{
   "code":def addd(a,b): return a+b,
   "isCodingQuestion": true
   }}
     """

response = client.chat.completions.create(
    model="gemini-2.5-flash-lite",
    messages=[
        {"role":"system", "content": SYSTEM_PROMPT},
        {"role":"user", "content":" code finonacci series function"}
    ]
)

print(response.choices[0].message.content)