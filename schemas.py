from datetime import datetime

from google.cloud.firestore import Client, CollectionReference # type: ignore
from langchain_core.messages import AnyMessage
from pydantic import BaseModel, Field


class Feedback(BaseModel):
    """ Represents feeback for a message.

    Attributest:
        score: The score of the feedback.
        comment: The comment of the feedback.
    """
    score: float
    comment: str | None


class MessageWithMetadata(BaseModel):
    """ Wraps a message and adds metadata.

    Args:
        session_id: Unique id for a session.
        user_id: Id of a user.
        message: LangChain message.
        created_at: Creation time of the message.
        turn: Order of the message when inserted in batch.
        feedback: Feedback for the message.
    """
    session_id: str
    user_id: str
    message: AnyMessage
    created_at: datetime = Field(default_factory=datetime.now)
    turn: int = Field(default=0)
    feedback: Feedback | None = Field(default=None)
