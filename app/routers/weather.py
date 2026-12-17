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


# 05 天気API
# 指定された場所の天気情報を外部APIから取得して返す
@router.get("/api/get-weather")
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
    
   