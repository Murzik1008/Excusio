import logging
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from apscheduler.schedulers.background import BackgroundScheduler

from database import SessionLocal
from routers.head_auth import router
from routers.student_auth import router as student_auth_router
from routers.get_skip import fetch_and_sync_absences, router as sync_router
from routers.student_explanations import router as my_draft
from routers.submit_explanation import router as submit_router
from routers.admin_explanations import router as admin_explanations_router
from routers.download_file import router as download_file_router
from routers.check_explanation import router as check_explanation_router
from routers.ai import router as ai_router
from logger import setup_logging

setup_logging()
logger = logging.getLogger("app")

app = FastAPI(
    title="Excusio API",
    description="API для информационной системы управления объяснительными",
    version="1.0.0",
)

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.exception("Необработанная ошибка при запросе %s: %s", request.url.path, exc)
    return JSONResponse(status_code=500, content={"detail": "Внутренняя ошибка сервера"})

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def scheduled_sync_job():
    db = SessionLocal()
    try:
        logger.info("Запуск автоматической синхронизации")
        result = fetch_and_sync_absences(db)
        logger.info("Автоматическая синхронизация завершена: %s", result)
    except Exception as e:
        logger.exception("Ошибка автоматической синхронизации: %s", e)
    finally:
        db.close()

scheduler = BackgroundScheduler()
scheduler.add_job(scheduled_sync_job, "cron", hour=0, minute=0)

@app.on_event("startup")
def startup_event():
    scheduler.start()
    logger.info("Планировщик синхронизации запущен")

@app.on_event("shutdown")
def shutdown_event():
    scheduler.shutdown()
    logger.info("Планировщик синхронизации остановлен")

app.include_router(router)
app.include_router(student_auth_router)
app.include_router(sync_router)
app.include_router(my_draft)
app.include_router(submit_router)
app.include_router(admin_explanations_router)
app.include_router(download_file_router)
app.include_router(check_explanation_router)
app.include_router(ai_router)
