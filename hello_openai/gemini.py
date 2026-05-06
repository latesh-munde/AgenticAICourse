from google import genai


client = genai.Client(api_key="AIzaSyA52DcJah5UV5kJpKMl8DLwKj2AFL69myY")


response = client.models.generate_content(
    model="gemini-2.5-flash-lite",
    contents='hi there',
)

print(response.text)