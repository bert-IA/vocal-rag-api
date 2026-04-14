from fastapi import FastAPI
from app.api.routes.vocaux import router as vocaux_router
import logging

logging.basicConfig(level=logging.INFO, format="%(levelname)s - %(message)s")
logging.getLogger("google").setLevel(logging.WARNING)
logging.getLogger("httpx").setLevel(logging.WARNING)

app = FastAPI()

app.include_router(vocaux_router, prefix="/vocaux")
