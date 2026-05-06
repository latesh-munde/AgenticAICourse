from dotenv import load_dotenv
from mem0 import Memory
import os
# from groq import Groq
import json
from openai import OpenAI

load_dotenv()
# GROQ_API_KEY = os.getenv("GROQ_API_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# client = Groq(api_key=GROQ_API_KEY)
client = OpenAI()

# configuration tell that ,what to connect and how to connect
config = {
    "version":"v1.1",
    "embedder":{ # gives embedding model, how to provide embedding
        "provider":"openai",
        "config":{"api_key":OPENAI_API_KEY, "model":"text-embedding-3-small"}
    },
    "llm":{ # which llm want to use to extract out memory
         "provider":"openai",
        "config":{"api_key":OPENAI_API_KEY, "model":"gpt-4.1"}
    },
    "graph_store":{
        "provider":"neo4j",
        "config":{
            "url": os.getenv("NEO4J_URI"),
            "username":os.getenv("NEO4J_USERNAME"),
            "password": os.getenv("NEO4J_PASSWORD")
        }
    },
    "vector_store":{
         "provider":"qdrant",
         "config":{
             "host":"localhost",
             "port":6333
         }
    }
} 
#  using this, we can query in memory, add to memeory 
mem_client = Memory.from_config(config)

while True:
    user_query = input("> ")
    if user_query.lower() in ["exit", "quit"]:
        break

    # search_memory = mem_client.search(user_id="latesh",query=user_query)

    # memories = [
    #     f"ID: {mem.get("id")}\nMemory: {mem.get("memory")}" for mem in search_memory
    # ]

    # SYSTEM_PROMPT = f"""
    #     Here is the context about the user:
    #     {json.dumps(memories)}
    # """

    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=[
            # {"role":"system", "content":SYSTEM_PROMPT},
            {"role":"user", "content":user_query}
        ]
    )

    ai_response = response.choices[0].message.content
    print("AI:", ai_response)

    #we want conversation to add in memory
    mem_client.add( #adds and automatically extracts facsts, sematic etc
        user_id="latesh", #have to pass user id, to store data realted to user
        messages=[
            {"role":"user", "content": user_query},
            {"role":"assistant", "content": ai_response},
        ]
    )

    print("memory has been saved")