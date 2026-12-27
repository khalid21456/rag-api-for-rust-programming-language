import logging
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from langchain_openai import ChatOpenAI
from openai import OpenAIError
from pymongo.errors import PyMongoError

from chat_repository import ChatRepository
from database import get_client, get_database_name
from RAG_function import RAG
from schemas import AskRequest, AskResponse, Chat, ChatId, ChatSummary, Message
from vectorstore import get_vectorstore

logger = logging.getLogger("uvicorn.error")


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.retriever = get_vectorstore().as_retriever(
        search_type="similarity",
        search_kwargs={"k": 5},
    )
    app.state.llm = ChatOpenAI(
        model=os.environ["OPENAI_MODEL"],
        timeout=30,
        max_retries=2,
    )
    with get_client() as client:
        app.state.chats = ChatRepository(client[get_database_name()]["chat"])
        app.state.chats.create_indexes()
        yield


app = FastAPI(title="RAG rust", version="1.0", lifespan=lifespan)


@app.exception_handler(OpenAIError)
def handle_openai_error(request: Request, error: OpenAIError):
    logger.error("OpenAI request failed: %s", error)
    return JSONResponse(
        status_code=502,
        content={"detail": "OpenAI could not answer. Check your API key and quota, then try again."},
    )


@app.exception_handler(PyMongoError)
def handle_mongo_error(request: Request, error: PyMongoError):
    logger.error("MongoDB request failed: %s", error)
    return JSONResponse(
        status_code=503,
        content={"detail": "The chat database is unavailable. Check that MongoDB is running."},
    )


def chat_not_found() -> HTTPException:
    return HTTPException(status_code=404, detail="This chat no longer exists.")


@app.get("/health")
async def health():
    return {"status": "OK"}


@app.post("/ask")
def ask(body: AskRequest, request: Request) -> AskResponse:
    state = request.app.state
    if body.chat_id and not state.chats.exists(body.chat_id):
        raise chat_not_found()

    question = Message(role="user", content=body.question)
    answer = RAG(body.question, retriever=state.retriever, llm=state.llm)
    messages = [question, Message(role="assistant", content=answer)]

    if body.chat_id:
        chat = state.chats.append(body.chat_id, messages)
    else:
        chat = state.chats.create(messages)
    if chat is None:
        raise chat_not_found()
    return AskResponse(answer=answer, chat=chat)


@app.get("/chats")
def list_chats(request: Request) -> list[ChatSummary]:
    return request.app.state.chats.list_all()


@app.get("/chats/{chat_id}")
def get_chat(chat_id: ChatId, request: Request) -> Chat:
    chat = request.app.state.chats.get(chat_id)
    if chat is None:
        raise chat_not_found()
    return chat


@app.delete("/chats/{chat_id}", status_code=204)
def delete_chat(chat_id: ChatId, request: Request) -> None:
    if not request.app.state.chats.delete(chat_id):
        raise chat_not_found()
