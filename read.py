from google.cloud.firestore import Client, CollectionReference # type: ignore
from langchain_core.messages import AnyMessage

from schemas import MessageWithMetadata


class ReadFromFirestore:
    """ Class to read messages in Firestore.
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

    def retrieve_messages(self, session_id: str) -> list[AnyMessage]:
        """ Retrieves session messages for a specific session_id.

        Args:
            session_id: Unique id for a session.

        Returns:
            List of messages.
        """
        collection = self._get_message_collection(session_id=session_id)

        messages_list: list[MessageWithMetadata] = []
        for document in collection.stream():
            document_dict: dict = document.to_dict()
            message = MessageWithMetadata.model_validate(document_dict)
            messages_list.append(message)

        messages_list.sort(key=lambda x: (x.created_at, x.order))

        return [item.message for item in messages_list]

    def _get_message_collection(self, session_id: str) -> CollectionReference:
        return self._client.collection("sessions").document(session_id).collection("messages")
