from contextlib import asynccontextmanager
from fastapi import FastAPI 
import logging
from app.db import models
from app.db.db import engine
from app.routes import products
from app.services import periodic_update
models.Base.metadata.create_all(bind=engine)

@asynccontextmanager
async def lifespan(app: FastAPI):
    await periodic_update.price_check_task()
    yield

app = FastAPI(lifespan=lifespan)
logging.basicConfig(
    level=logging.DEBUG,   
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)

app.include_router(products.router)