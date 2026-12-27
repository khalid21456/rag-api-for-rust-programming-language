from datetime import UTC, datetime
from typing import Annotated, Literal

from pydantic import AliasChoices, BaseModel, BeforeValidator, Field, StringConstraints

StoredId = Annotated[str, BeforeValidator(str)]
ChatId = Annotated[str, StringConstraints(pattern=r"^[0-9a-f]{24}$")]
Question = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=4000)
]


def utc_now() -> datetime:
    return datetime.now(UTC)


class Message(BaseModel):
    role: Literal["user", "assistant"]
    content: str
    created_at: datetime = Field(default_factory=utc_now)


class NewChat(BaseModel):
    title: str
    messages: list[Message]
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)


class ChatSummary(BaseModel):
    id: StoredId = Field(validation_alias=AliasChoices("_id", "id"))
    title: str
    created_at: datetime
    updated_at: datetime


class Chat(ChatSummary):
    messages: list[Message]


class AskRequest(BaseModel):
    question: Question
    chat_id: ChatId | None = None


class AskResponse(BaseModel):
    answer: str
    chat: Chat
