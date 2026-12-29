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
from datetime import datetime,date

router = APIRouter()



# Todo関連API
# 指定されたステータスに応じてTodoを取得し、JSON形式で返す
@router.get("/api/todos")#1
def get_todos(status: str | None = None,db:Session=Depends(get_db)):#dbという名前のセッション作成
    try:
        query=db.query(Todo);#Todoクラスにマッピング
        if status=="completed":
            query=query.filter(Todo.completed==True)
        elif status=="active":
            query=query.filter(Todo.completed==False)
        
        #この段階ではただのtodosテーブルからデータ取得しただけ。(relationはまだ実行されていない)
        todos=query.all()
        #左側の変数名はjsonの項目名
        return[{
            "id":todo.id,
        
            "title":todo.title,
            "completed":todo.completed,    
            "priority":todo.priority,    
            "category":todo.category,    
            "due_date":todo.due_date,
            "project_id": todo.project_id,
            #ここでrelationで以下SQlが実行
            #SELECT *
            #FROM projects
            #WHERE projects.id = todos.project_id;
            "project_name": todo.project.name,
            "case_id": todo.case_id,
            "case_name": todo.case.name if todo.case else None,
        }
        for todo in todos]
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500,detail="Database Error")

#本日納期または納期オーバーのタスク取得
@router.get("/api/todos/due")
def get_due_todos(db:Session=Depends(get_db)):
    query=db.query(Todo).filter((Todo.due_date<=date.today())&(Todo.completed==False))
    due_todos=query.all()
    print("due date")
    print(due_todos)
    return due_todos

        
@router.get("/api/todos/{todo_id}")#2
def get_todo(todo_id:int,db:Session=Depends(get_db)):
    try:
        todo=db.query(Todo).filter(Todo.id==todo_id).first()
            
        if todo is None:
            raise HTTPException(status_code=404,detail="Todo not found")
        return todo
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500,detail="Database Error")
    
# リクエストで受け取ったデータをもとに、新しいTodoを登録する
#jsで値を受け取る、それをTodoCreateというデータ設計図で、todo_newという名前で扱う。
@router.post("/api/todos")#3
def add_todo(todo_new:TodoCreate,case_id:int,db:Session=Depends(get_db)):
    try:
        case=db.query(Case).filter(Case.id==case_id).first()
        if case is None:
            raise HTTPException(status_code=404,detail="Case not found")
    
        todo = Todo(
        title=todo_new.title,
        priority=todo_new.priority,
        due_date=todo_new.due_date,
        project_id=case.project_id,
        case_id=case_id
        )
        db.add(todo)
        db.commit()
        db.refresh(todo)
        return todo
    
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=500,detail="Database Error")
        

# 指定されたIDのTodoの完了状態、または登録内容を更新する
#{todo_id}はパスパラメーター(PathParameter)と呼ばれるもの。
#todo_idという変数名でpythonで扱える
@router.patch("/api/todos/{todo_id}")#4
def patch_todo(todo_id:int,db:Session=Depends(get_db),todo_update:TodoCreate| None = None):
    
    try:
        todo=db.get(Todo,todo_id)
        if todo is None:
            raise HTTPException(status_code=404, detail="Todo not found")
        if todo_update is None:
            todo.completed=True
            todo.completed_at = datetime.now()  # 追加
            db.commit()
        else:
            todo.title=todo_update.title
            todo.priority=todo_update.priority
            todo.due_date=todo_update.due_date
            db.commit()
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=500,detail="Database Error")
        
        
# 指定されたIDのTodoを削除する
@router.delete("/api/todos/{todo_id}")#5
def delete_todo(todo_id:int,db:Session=Depends(get_db)):
    try:
        todo=db.get(Todo,todo_id)
        if todo is None:
            raise HTTPException(status_code=404,detail="Todo not found")
        
        db.delete(todo)
        db.commit()
        
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=500,detail="Database Error")


# 件数取得API
# Todoの総数・完了数・未完了数を取得して返す
@router.get("/api/count/") 
def get_count(db:Session=Depends(get_db)):
    try:
        count_all=db.query(Todo).count()
        count_completed=db.query(Todo).filter(Todo.completed==True).count()
        count_not_completed=db.query(Todo).filter(Todo.completed==False).count()
    
        return{
        
            "count_all":count_all,
            "count_completed":count_completed,
            "count_not_completed":count_not_completed,
        }
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500,detail="Database Error")
    
    

    