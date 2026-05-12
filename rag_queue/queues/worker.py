from dotenv import load_dotenv
from openai import OpenAI
from langchain_openai import OpenAIEmbeddings
from langchain_qdrant import QdrantVectorStore
import os

load_dotenv()

client = OpenAI(
    api_key=os.environ.get("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1",
)


embedding_model = OpenAIEmbeddings(
    model="text-embedding-3-large"
)

vector_db = QdrantVectorStore.from_existing_collection(
    embedding=embedding_model,
    url="http://localhost:6333",
    collection_name="learning_rag"
)

# user gives query and then retrieval
# given function is run inside a queue worker
def process_query(query:str):
    serach_results = vector_db.similarity_search(query=query)

    context = "\n\n\n".join([f"Page Content: { result.page_content}\nPage Number:{result.metadata['page_label']}\nFile Location: {result.metadata['source']}" for result in serach_results])

    SYSTEM_PROMPT = f""" 
    You are an helpful AI assitant who answers user query based on the available context retrieved from a PDF file along with page_contents and page number.

    You should only ans the user based on the following context and navigate the user to open the right page number to know more.

    Context:
    {context}
    """

    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
       messages=[
        {"role":"system", "content":SYSTEM_PROMPT},
         {"role":"user", "content":query}
       ]
    )

    
    print(f"{response.choices[0].message}")

    return response.choices[0].message.content


