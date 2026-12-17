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


@router.get("/api/worklog/") 
def get_worklog(year:int,month:int,db:Session=Depends(get_db)):
    start=datetime(year,month,1)
    if month == 12:
        
        end = datetime(year + 1, 1, 1)
    else:
        end = datetime(year, month + 1, 1)
    
    todos=db.query(Todo).filter(Todo.completed==True,Todo.completed_at>=start,Todo.completed_at<end).order_by(Todo.completed_at).all()
    
    return [{
        
        "id": todo.id,
        "title": todo.title,
        "completed_at": todo.completed_at,
        "project_name": todo.project.name,
        "case_name": todo.case.name if todo.case else None
    }for todo in todos
    ]