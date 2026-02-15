from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import uuid
import requests
from summarizer_service.models import Summary

router = APIRouter(prefix="/summary", tags=["Summary"])

class SummaryCreate(BaseModel):
    input_text: str

USER_SERVICE='http://127.0.0.1:8000'

@router.post("/")
def create_summary(data:SummaryCreate):

    response=requests.post(USER_SERVICE+f"/summarization/{data.user_id}",timeout=10)
    if response.status_code==200:
        summary=Summary.create(
            input_text=data.input_text,
            status=False
        )

        return {
            "id": summary.id,
            "status":summary.status
        }
    else:
        return {"Error":"You have maximum limit"}


@router.get("/{summary_id}")
def check_status(summary_id):
    try:
        record=Summary.get(id=summary_id)
    except Summary.DoesNotExist:
        raise HTTPException(status_code=404, detail="Record not found")
    
    if record.status:
        return {
            "status":"Completed",
            "output_text":record.output_text
        }
    
    else:
        return {
            "status":"Processing"
        }