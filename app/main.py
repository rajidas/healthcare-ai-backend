from fastapi import FastAPI
from app.config import settings
from app.api.chat import router as chat_router

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION
)

# @app.get("/")
# def root():
#     return {
#         "application":settings.APP_NAME,
#         "version":settings.APP_VERSION,
#         "model":settings.GEMINI_MODEL,
#         "debug":settings.DEBUG
#     }
app.include_router(chat_router)