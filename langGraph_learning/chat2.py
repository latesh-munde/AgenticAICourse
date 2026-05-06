from dotenv import load_dotenv
from typing_extensions import TypedDict
from typing import Optional, Literal
from langgraph.graph import StateGraph, START, END
from openai import OpenAI
from groq import Groq
import os

load_dotenv()

client = OpenAI()
client2 = Groq(api_key=os.getenv("GROQ_API_KEY"))


class State(TypedDict):
    user_query: str
    llm_output:Optional[str]
    is_good:Optional[bool]

def chatbot(state:State):
    response = client.chat.completions.create(
        model="gpt-4",
        messages=[
            {"role":"user", "content":state.get("user_query")}
            ]
    )

    state["llm_output"] = response.choices[0].message.content
    return state

def evalute_response(state:State)->Literal["chatbot_groq", "endnode"]:
    if False:
        return "endnode"
    
    return "chatbot_groq"

def chatbot_groq(state:State):
    response = client2.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role":"user", "content":state.get("user_query")}]
    )
    

    state["llm_output"] = response.choices[0].message.content
    return state

def endnode(state:State):
    return state

graph_builder = StateGraph(State)

graph_builder.add_node("chatbot", chatbot)
graph_builder.add_node("chatbot_groq", chatbot_groq)
graph_builder.add_node("endnode", endnode)

graph_builder.add_edge(START, "chatbot")
graph_builder.add_conditional_edges("chatbot", evalute_response)

graph_builder.add_edge("chatbot_groq", "endnode")
graph_builder.add_edge("endnode", END)


graph = graph_builder.compile() 

updated_state = graph.invoke(State({"user_query":"hi, what is 2+2"}))
print("\n\nupdated state", updated_state)