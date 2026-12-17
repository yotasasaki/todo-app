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


@router.get("/api/projects")#12
def get_projects(db:Session=Depends(get_db)):
    try:
        query=db.query(Project)
        projects=query.all()
    
        return[{
            "id":project.id,
            "name":project.name,
            "created_at":project.created_at,
        }
        for project in projects]
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500,detail="Database Error")
    
    

#Projectに属するCase一覧取得
@router.get("/api/projects/{project_id}/cases")#19
def get_project_cases(project_id:int,db:Session=Depends(get_db)):
    try:
        cases=db.query(Case).filter(Case.project_id==project_id).all()
        return cases
    
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500,detail="Database Error")
