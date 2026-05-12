from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI, Query
from .client.rq_client import redis_conn
from .queues.worker import process_query

app = FastAPI()

@app.get('/')
def root():
    return {"status":"server is up and running"}

@app.post('/chat')
def chat(
        query: str = Query(..., description="The chat query of user")
):
    job = redis_conn.enqueue(process_query, query) 
    # passes query to process_query function and and pushes that function in queue

    return {"status":"queued", "job_id": job.id}

@app.get('/job-status')
def get_result(
        job_id: str = Query(..., description="Job ID")
):
    job = redis_conn.fetch_job(job_id=job_id)
    result = job.return_value()

    return {"reuslt" : result}
