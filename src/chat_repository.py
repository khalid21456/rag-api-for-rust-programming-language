from bson import ObjectId
from pymongo import DESCENDING, ReturnDocument
from pymongo.collection import Collection

from schemas import Chat, ChatSummary, Message, NewChat, utc_now

TITLE_LENGTH = 60


def make_title(question: str) -> str:
    title = " ".join(question.split())
    if len(title) <= TITLE_LENGTH:
        return title
    return title[: TITLE_LENGTH - 1].rstrip() + "…"


class ChatRepository:
    def __init__(self, collection: Collection):
        self.collection = collection

    def create_indexes(self) -> None:
        self.collection.create_index([("updated_at", DESCENDING)])

    def list_all(self) -> list[ChatSummary]:
        documents = self.collection.find({}, {"messages": 0}).sort("updated_at", DESCENDING)
        return [ChatSummary.model_validate(document) for document in documents]

    def get(self, chat_id: str) -> Chat | None:
        document = self.collection.find_one({"_id": ObjectId(chat_id)})
        return Chat.model_validate(document) if document else None

    def exists(self, chat_id: str) -> bool:
        return self.collection.find_one({"_id": ObjectId(chat_id)}, {"_id": 1}) is not None

    def create(self, messages: list[Message]) -> Chat:
        document = NewChat(
            title=make_title(messages[0].content), messages=messages
        ).model_dump()
        self.collection.insert_one(document)
        return Chat.model_validate(document)

    def append(self, chat_id: str, messages: list[Message]) -> Chat | None:
        document = self.collection.find_one_and_update(
            {"_id": ObjectId(chat_id)},
            {
                "$push": {"messages": {"$each": [m.model_dump() for m in messages]}},
                "$set": {"updated_at": utc_now()},
            },
            return_document=ReturnDocument.AFTER,
        )
        return Chat.model_validate(document) if document else None

    def delete(self, chat_id: str) -> bool:
        return self.collection.delete_one({"_id": ObjectId(chat_id)}).deleted_count == 1
