from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.routes import (
    auth,
    eval,
    restaurants,
    cart,
    orders,
    chat
)
from app.mcp_server.server import mcp, create_mcp_app


mcp_app = create_mcp_app()


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with mcp.session_manager.run():
        yield


app = FastAPI(
    title="Twiggy Genie API",
    version="1.0.0",
    lifespan=lifespan
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


app.include_router(auth.router)
app.include_router(eval.router)
app.include_router(restaurants.router)
app.include_router(cart.router)
app.include_router(orders.router)
app.include_router(chat.router)


@app.get("/")
def root():
    return {
        "message": "Welcome to Twiggy Genie API"
    }


@app.get("/api/health")
def health():
    return {"status": "healthy"}


app.mount("/", mcp_app)
