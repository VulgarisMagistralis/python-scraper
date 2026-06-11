from contextlib import asynccontextmanager
import logging
from fastapi import FastAPI
from app.db.db import init_db
from app.log.logger import setup_logger
from app.routes import products
from app.services import periodic_update


@asynccontextmanager
async def lifespan(app: FastAPI):
    await periodic_update.price_check_task()
    yield
    periodic_update.stop_price_check_task()


app = FastAPI(
    title="Price Tracker",
    description="Scrapes and tracks product prices across multiple retailers.",
    version="1.0.0",
    lifespan=lifespan,
)

setup_logger(logging.INFO)
init_db()
app.include_router(products.router)