from dotenv import load_dotenv
from typing_extensions import TypedDict
from typing import Annotated
from langgraph.graph.message import add_messages
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.mongodb import MongoDBSaver  

from langchain_groq import ChatGroq

load_dotenv()

llm = ChatGroq(
    model="qwen/qwen3-32b"
)

class State(TypedDict):
    messages: Annotated[list, add_messages] #always keep adding msg to annotation

def chatbot(state:State):
    response = llm.invoke(state.get("messages"))
    return{"messages":[response]}


graph_builder = StateGraph(State)

graph_builder.add_node("chatbot", chatbot)

graph_builder.add_edge(START, "chatbot")
graph_builder.add_edge("chatbot", END)


graph = graph_builder.compile() 

def compile_graph_checkpointer(checkpointer):
    return graph_builder.compile(checkpointer=checkpointer)

DB_URL = "mongodb://admin:admin@localhost:27017"
with MongoDBSaver.from_conn_string(DB_URL) as checkpointer:
    graph_with_checkpointer = compile_graph_checkpointer(checkpointer=checkpointer)

    config = {
        "configurable": {
            "thread_id": "Latesh" # if change thread, then it will be in diffrent memory
        }
    }

    for chunk in graph_with_checkpointer.stream(
        State({"messages":["hi, what is my name"]}),
        config,
        stream_mode="values"
    ):
           chunk["messages"][-1].pretty_print()
    
