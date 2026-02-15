from fastapi import FastAPI
import summarizer_service.database
from summarizer_service.routers.summary import router

app=FastAPI(title="Summary API")
app.include_router(router)

@app.get("/")
def root():
    return {"message":"API working"}