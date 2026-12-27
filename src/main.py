import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field


from RAG_function import RAG
from vectorstore import get_vectorstore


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
    yield


app = FastAPI(title="RAG rust", version="1.0", lifespan=lifespan)


class AskRequest(BaseModel):
    question: str = Field(min_length=1)


class AskResponse(BaseModel):
    answer: str


@app.get("/health")
async def health():
    return {"status": "OK"}


@app.post("/ask")
def ask(body: AskRequest, request: Request) -> AskResponse:
    state = request.app.state
    answer = RAG(body.question, retriever=state.retriever, llm=state.llm)
    return AskResponse(answer=answer)
