from fastapi import FastAPI
from summarizer import batch_summarize

app=FastAPI(title="Summarizer API")

@app.post("/")
def process_batch(batch:dict):
    n=len(batch)
    summaries=batch_summarize(list(batch.values()),batch_size=32)
    res_batch={}
    ids=list(batch.keys())

    for i in range(n):
        res_batch[ids[i]]=summaries[i]

    return res_batch