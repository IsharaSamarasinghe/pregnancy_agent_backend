from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.auth import router as auth_router
from api.insights import router as insights_router
from api.reminders import router as reminder_router
from api.chat import router as chat_router
from api.tracker import router as tracker_router

app = FastAPI(title="Pregnancy AI Agent")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(insights_router)
app.include_router(reminder_router)
app.include_router(chat_router)
app.include_router(tracker_router)