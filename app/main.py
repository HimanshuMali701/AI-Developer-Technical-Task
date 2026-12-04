
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database.mongodb import check_database_connection
from app.routes.summarise import router
from app.services.model_service import load_model


@asynccontextmanager
async def lifespan(app: FastAPI):

    check_database_connection()

    tokenizer, model = load_model()

    app.state.tokenizer = tokenizer
    app.state.model = model

    yield

    del app.state.model
    del app.state.tokenizer


app = FastAPI(
    title="Streaming Document Summarizer API",
    description="AI-powered streaming document summarization",
    version="1.0.0",
    lifespan=lifespan
)


app.include_router(router)


@app.get("/")
def home():
    return {
        "message": "Document Summarizer API Running"
    }
