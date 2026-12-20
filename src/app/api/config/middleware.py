from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.config.config import settings


def register_middleware(app: FastAPI):
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[settings.FRONTEND_URL],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"]
    )
