from redis import Redis
from rq import Queue

#establishes conncection

conn = Redis(
    host="localhost",
    port="6379"
)


redis_conn = Queue(connection=conn)