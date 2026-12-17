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


#Pythonの関数・メソッドはsnake_case
#Pythonの変数はsnake_case

#静的ファイルのディレクトリ
static_dir = BASE_DIR / "static"
#FastAPIアプリケーションを作成

# HTMLテンプレートの保存先を設定
templates=Jinja2Templates(directory=static_dir)




# 02 ページ表示
@router.get("/",response_class=HTMLResponse)#HTMLと言うルール(設計図)を渡している。
def top_page(request:Request)->HTMLResponse:#->HTMLResponseは単純にhtmlを返しますよと言っている
    return templates.TemplateResponse("main.html",{"request":request})


@router.get("/english",response_class=HTMLResponse)#HTMLと言うルール(設計図)を渡している。
def english_page(request:Request)->HTMLResponse:#->HTMLResponseは単純にhtmlを返しますよと言っている
    return templates.TemplateResponse("english.html",{"request":request})


@router.get("/worklog",response_class=HTMLResponse)#HTMLと言うルール(設計図)を渡している。
def worklog_page(request:Request)->HTMLResponse:#->HTMLResponseは単純にhtmlを返しますよと言っている
    return templates.TemplateResponse("worklog.html",{"request":request})