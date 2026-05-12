# from ollama import chat

# response = chat(
#     model='gemma2:2b',
#     messages=[{'role': 'user', 'content': 'why sky is blue!'}],
# )
# print(response.message.content)

from ollama import chat
from ollama import ChatResponse

response: ChatResponse = chat(model='gemma3', messages=[
  {
    'role': 'user',
    'content': 'Why is the sky blue?',
  },
])
# print(response['message']['content'])
# or access fields directly from the response object
print(response.message.content)