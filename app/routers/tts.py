from fastapi import APIRouter
# 01 Import・初期設定
from fastapi import FastAPI, Depends, Request, HTTPException
from fastapi.responses import HTMLResponse
from starlette.templating import Jinja2Templates
from ..config import BASE_DIR, settings
from fastapi.staticfiles import StaticFiles
from ..database import get_db
from ..models import Todo, Case, Project
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError,OperationalError,SQLAlchemyError
from ..schemas import TodoCreate,CaseCreate,CaseUpdate,CaseCompleteUpdate,TextPost
import requests
from datetime import datetime

router = APIRouter()


@router.post("/api/tts")
def post_text_test(text_new:TextPost):
    url="http://127.0.0.1:8000/api/generate"
    
    
    data={
        "max_new_frames":375,
        "voice_clone_max_text_tokens":75,
        "text_temperature":1,
        #"attn_implementation"=model_default,
        "audio_repetition_penalty":1.2,
        #"enable_normalize_tts_text":1,
        "enable_text_normalization":1,
        "codec_max_batch_size":0,
        "audio_temperature":0.8,
        "text":text_new.text,
        "tts_max_batch_size":0,
        "text_top_k":50,
        "seed":1234,
        "cpu_threads":1,
        "text_top_p":1,
        #"demo_id": ,
        "audio_top_k":25,
        
        "audio_top_p":0.95,
        "do_sample":1
    }
    VOICE_PROMPT_PATH = BASE_DIR / "assets" / "voice" / "miku_35sec.wav"
    with open(VOICE_PROMPT_PATH,"rb") as audio_file:
        
        files={
            "prompt_audio":("miku_35sec.wav",audio_file,"audio/wav")
        }
        response=requests.post(url,data=data,files=files)
        
    
    
    return response.json()
