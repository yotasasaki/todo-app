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



@router.get("/api/cases")#6
def get_cases(db:Session=Depends(get_db)):
    try:
        query=db.query(Case)
        cases=query.all()
    
        return[{
            "id":case.id,
            "project_id":case.project_id,
            "name":case.name,
            "description":case.description,
            "created_at":case.created_at,
            "completed_at":case.completed_at,
            "completed":case.completed
        }
        for case in cases]
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500, detail="Database Error")
    
@router.get("/api/cases/{case_id}")#7
def get_case(case_id:int,db:Session=Depends(get_db)):
    
    try:
        case=db.query(Case).filter(Case.id==case_id).first()
        
        if case is None:
            raise HTTPException(status_code=404,detail="Case not found")
        
        return case
    
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500,detail="Database Error")
        
    
    

@router.post("/api/cases")#8
def add_case(case_new:CaseCreate,project_id:int,db:Session=Depends(get_db)):
    
    try:
        project=db.query(Project).filter(Project.id==project_id).first()
        if project is None:
            raise HTTPException(status_code=404,detail="Project not found")
        case=Case(
        project_id=project_id,
        name=case_new.name,
        description=case_new.description
        )
        db.add(case)
        db.commit()
        db.refresh(case)
    
        return case
    
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=500,detail="Database Error")
    

@router.patch("/api/cases/{case_id}")#9
def patch_case(case_id:int,case_update:CaseUpdate,db:Session=Depends(get_db)):
    try:
        case=db.query(Case).filter(Case.id==case_id).first()
        if case is None:
            raise HTTPException(status_code=404, detail="Case not found")
        case.name=case_update.name
        case.description=case_update.description
        case.project_id=case_update.project_id
    
        db.commit()
        db.refresh(case)
        return case
    
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=500,detail="Database Error")

@router.patch("/api/cases/{case_id}/complete")#10
def patch_case_complete(case_id:int,case_update_complete:CaseCompleteUpdate,db:Session=Depends(get_db)):
    try:
        
        case=db.query(Case).filter(Case.id==case_id).first()
    
        if case is None:
            raise HTTPException(status_code=404, detail="Case not found")
        
    
        case.completed=case_update_complete.completed
        case.completed_at = datetime.now()
    
       
        db.commit()
        db.refresh(case)
        return case
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=500,detail="Database Error")

# 指定されたIDのCaseを削除する
@router.delete("/api/cases/{case_id}")#11
def delete_case(case_id:int,db:Session=Depends(get_db)):
    try:
        case=db.query(Case).filter(Case.id==case_id).first()
        if case is None:
            raise HTTPException(status_code=404,detail="Case not found")
        db.delete(case)
        db.commit()
        
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=500,detail="Database Error")
    

#Caseに属するTodo一覧取得
@router.get("/api/cases/{case_id}/todos")#17
def get_case_todos(case_id:int,db:Session=Depends(get_db)):
    try:
        todos=db.query(Todo).filter(Todo.case_id==case_id).all()
        return todos
    
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500,detail="Database Error")

#Caseに属するTodoを削除
@router.delete("/api/cases/{case_id}/todos")#18
def delete_case_todos(case_id:int,db:Session=Depends(get_db)):
    try:
        todos=db.query(Todo).filter(Todo.case_id==case_id).all()
    
        for todo in todos:
            db.delete(todo)
        db.commit()
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=500,detail="Database Error")