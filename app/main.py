from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from .config import BASE_DIR
from .routers import cases, pages, projects, todos, tts, weather, worklog

app = FastAPI()

app.mount(
    "/static",
    StaticFiles(directory=BASE_DIR / "static"),
    name="static",
)

app.include_router(pages.router)
app.include_router(todos.router)
app.include_router(cases.router)
app.include_router(projects.router)
app.include_router(weather.router)
app.include_router(worklog.router)
app.include_router(tts.router)