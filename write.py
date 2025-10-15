import uuid

from google.cloud.firestore import Client, CollectionReference # type: ignore
from langchain_core.messages import AnyMessage

from schemas import MessageWithMetadata, Feedback


class WriteToFirestore:
    """ Class to store messages in Firestore.
    """

    def __init__(
            self,
            database: str | None = "your-db"
    ) -> None:
        """ Constructor.

        Args:
            database: The name of the database.
        """
        self._client = Client(database=database)

    def store_messages(self, session_id: str, user_id: str, messages: list[AnyMessage]) -> None:
        """ Stores a series of messages.

        Args:
            session_id: Unique id for a session.
            user_id: Id of a user.
            messages: List of messages.
        """
        for message in messages:
            if not message.id:
                message.id = str(uuid.uuid4())

        messages_with_metadata = [
            MessageWithMetadata(
                session_id=session_id,
                user_id=user_id,
                turn=i,
                message=message
            )
            for i, message in enumerate(messages)
        ]

        batch = self._client.batch()
        collection = self._get_message_collection(session_id=session_id)

        for msg in messages_with_metadata:
            document_ref = collection.document(msg.message.id)
            batch.set(document_ref, msg.model_dump())

        batch.commit()

    def submit_feedback(
            self,
            session_id: str,
            message_id: str,
            feedback_score: float,
            feedback_comment: str | None = None
    ) -> None:
        """ Submits feedback for a message.

        Args:
            session_id: Unique id for a session.
            message_id: Id of a message.
            feedback_score: Score of the feedback.
            feedback_comment: Comment of the feedback.
        """
        collection = self._get_message_collection(session_id)
        document_ref = collection.document(message_id)

        document = document_ref.get()
        message = MessageWithMetadata.model_validate(document.to_dict())
        feedback = Feedback(score=feedback_score, comment=feedback_comment)
        message.feedback = feedback.model_copy()
        message.message.additional_kwargs["feedback"] = feedback.model_dump()

        document_ref.set(message.model_dump())

    def _get_message_collection(self, session_id: str) -> CollectionReference:
        return self._client.collection("sessions").document(session_id).collection("messages")
