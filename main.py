# 01 Import・初期設定
from fastapi import FastAPI, Depends, Request, HTTPException
from fastapi.responses import HTMLResponse
from starlette.templating import Jinja2Templates
from config import BASE_DIR, settings
from fastapi.staticfiles import StaticFiles
from database import get_db
from models import Todo, Case, Project
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError,OperationalError,SQLAlchemyError
from schemas import TodoCreate,CaseCreate,CaseUpdate,CaseCompleteUpdate,TextPost
import requests
from datetime import datetime

#Pythonの関数・メソッドはsnake_case
#Pythonの変数はsnake_case

#静的ファイルのディレクトリ
static_dir = BASE_DIR / "static"
#FastAPIアプリケーションを作成
app=FastAPI()
# HTMLテンプレートの保存先を設定
templates=Jinja2Templates(directory=static_dir)
#cssとjsファイルはこれで渡す
app.mount("/static",StaticFiles(directory=static_dir), name="static")


# 02 ページ表示
@app.get("/",response_class=HTMLResponse)#HTMLと言うルール(設計図)を渡している。
def top_page(request:Request)->HTMLResponse:#->HTMLResponseは単純にhtmlを返しますよと言っている
    return templates.TemplateResponse("main.html",{"request":request})

@app.get("/english",response_class=HTMLResponse)#HTMLと言うルール(設計図)を渡している。
def english_page(request:Request)->HTMLResponse:#->HTMLResponseは単純にhtmlを返しますよと言っている
    return templates.TemplateResponse("english.html",{"request":request})

@app.get("/worklog",response_class=HTMLResponse)#HTMLと言うルール(設計図)を渡している。
def worklog_page(request:Request)->HTMLResponse:#->HTMLResponseは単純にhtmlを返しますよと言っている
    return templates.TemplateResponse("worklog.html",{"request":request})


# 03 Todo関連API
# 指定されたステータスに応じてTodoを取得し、JSON形式で返す
@app.get("/api/todos")#1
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
        
        
    

@app.get("/api/todos/{todo_id}")#2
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
@app.post("/api/todos")#3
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
@app.patch("/api/todos/{todo_id}")#4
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
@app.delete("/api/todos/{todo_id}")#5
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


@app.get("/api/cases")#6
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
    
@app.get("/api/cases/{case_id}")#7
def get_case(case_id:int,db:Session=Depends(get_db)):
    
    try:
        case=db.query(Case).filter(Case.id==case_id).first()
        
        if case is None:
            raise HTTPException(status_code=404,detail="Case not found")
        
        return case
    
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500,detail="Database Error")
        
    
    
    
    

@app.post("/api/cases")#8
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
    

@app.patch("/api/cases/{case_id}")#9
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

@app.patch("/api/cases/{case_id}/complete")#10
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
@app.delete("/api/cases/{case_id}")#11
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
    
    

@app.get("/api/projects")#12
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

#Caseに属するTodo一覧取得
@app.get("/api/cases/{case_id}/todos")#17
def get_case_todos(case_id:int,db:Session=Depends(get_db)):
    try:
        todos=db.query(Todo).filter(Todo.case_id==case_id).all()
        return todos
    
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500,detail="Database Error")


#Caseに属するTodoを削除
@app.delete("/api/cases/{case_id}/todos")#18
def delete_case_todos(case_id:int,db:Session=Depends(get_db)):
    try:
        todos=db.query(Todo).filter(Todo.case_id==case_id).all()
    
        for todo in todos:
            db.delete(todo)
        db.commit()
    except SQLAlchemyError as e:
        db.rollback()
        raise HTTPException(status_code=500,detail="Database Error")
        
    
#Projectに属するCase一覧取得
@app.get("/api/projects/{project_id}/cases")#19
def get_project_cases(project_id:int,db:Session=Depends(get_db)):
    try:
        cases=db.query(Case).filter(Case.project_id==project_id).all()
        return cases
    
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500,detail="Database Error")




# 04 件数取得API
# Todoの総数・完了数・未完了数を取得して返す
@app.get("/api/count/") 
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
         
# 05 天気API
# 指定された場所の天気情報を外部APIから取得して返す
@app.get("/api/get-weather")
def get_weather(location:str,span:str):
    if location=="平塚":
        latitude=35.33
        longitude=139.35
    elif location=="大崎":
        latitude=35.62
        longitude=139.73
        
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "hourly": "weather_code,temperature_2m,precipitation_probability",
        "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max",
        "current":"temperature_2m,weather_code",
        "timezone": "Asia/Tokyo",
        "forecast_days":7,
        }
    
    try:
        response=requests.get(url,params=params,timeout=10)
        response.raise_for_status()#エラーの場合Exception（例外）を発生させる# 4xx, 5xxならHTTPErrorを発生
        data=response.json()
        
    except requests.exceptions.Timeout:
        raise HTTPException(status_code=504,detail="サーバーからのレスポンスタイムアウトです")
    
    except requests.exceptions.ConnectionError:
        raise HTTPException(status_code=503,detail="サーバーが一時的に利用できません")
    
    except requests.exceptions.HTTPError as e:
        raise HTTPException(status_code=502,detail="応答はしているが何かしらのエラーで正常に取得できません")
        
    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=502,detail="何かしらのエラーで正常に取得できません")
        
        
    #しっかりと分岐するのであれば上記だが、別に簡単に以下でも良い
    #except requests.exceptions.RequestException as e:
    #    print(e) 
    
        
    return{
        "data":data
    }
    
    
@app.post("/api/tts")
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


@app.get("/api/worklog/") 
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

    

    