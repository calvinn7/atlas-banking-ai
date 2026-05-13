"""Agent state definition for the LangGraph banking assistant."""

from typing import Annotated, Optional
from typing_extensions import TypedDict
from langgraph.graph.message import add_messages
from langchain_core.messages import AnyMessage


class AgentState(TypedDict):
    """
    Conversation state threaded through every node of the graph.

    Attributes
    ----------
    messages : list[AnyMessage]
        Full conversation history (human, AI, tool messages).
        Uses LangGraph's ``add_messages`` reducer so each node can
        simply return new messages to append.
    account_id : str | None
        Currently selected account context (set by the user or
        inferred by the agent).
    """

    messages: Annotated[list[AnyMessage], add_messages]
    account_id: Optional[str]
