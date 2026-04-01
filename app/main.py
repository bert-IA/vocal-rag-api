from fastapi import FastAPI
from app.api.routes.vocaux import router as vocaux_router

app = FastAPI()

app.include_router(vocaux_router, prefix="/vocaux")
