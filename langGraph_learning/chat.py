from dotenv import load_dotenv
from typing_extensions import TypedDict
from typing import Annotated
from langgraph.graph.message import add_messages
from langgraph.graph import StateGraph, START, END
# from langchain_openai import ChatOpenAI
from langchain_groq import ChatGroq

load_dotenv()

# llm = ChatOpenAI(
#     model="gpt-4.1-mini"
# )

llm = ChatGroq(
    model="qwen/qwen3-32b"
)

class State(TypedDict):
    messages: Annotated[list, add_messages] #always keep adding msg to annotation

def chatbot(state:State):
    response = llm.invoke(state.get("messages"))
    return{"messages":[response]}

def samplenode(state:State):
    print("\n\nInside samplnode", state)
    return{"messages":["Hi, from samplenode node"]}

graph_builder = StateGraph(State)

graph_builder.add_node("chatbot", chatbot)
graph_builder.add_node("samplenode", samplenode)

graph_builder.add_edge(START, "chatbot")
graph_builder.add_edge("chatbot", "samplenode")
graph_builder.add_edge("samplenode", END)


graph = graph_builder.compile() 

updated_state = graph.invoke(State({"messages":["hi, latesh here"]}))
print("\n\nupdated state", updated_state)