"""LangGraph agent — ReAct loop with tool calling for the banking assistant."""

import logging
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage
from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode

from config import settings
from agents.state import AgentState
from agents.tools import ALL_TOOLS
from agents.prompts import SYSTEM_PROMPT

logger = logging.getLogger(__name__)


def _build_model():
    """Construct the Gemini model with tools bound."""
    llm = ChatGoogleGenerativeAI(
        model=settings.GEMINI_MODEL,
        google_api_key=settings.GOOGLE_API_KEY,
        temperature=0.3,
        max_output_tokens=2048,
    )
    return llm.bind_tools(ALL_TOOLS)


# ---------------------------------------------------------------------------
# Graph nodes
# ---------------------------------------------------------------------------

_model_with_tools = None


def _get_model():
    """Lazy-init the model (avoids import-time API calls)."""
    global _model_with_tools
    if _model_with_tools is None:
        _model_with_tools = _build_model()
    return _model_with_tools


async def agent_node(state: AgentState) -> dict:
    """
    Core agent node — sends the conversation to Gemini and gets back
    either a text response or one or more tool calls.
    """
    model = _get_model()

    # Dynamically inject the selected account into the system prompt
    sys_prompt = SYSTEM_PROMPT
    if state.get("account_id"):
        sys_prompt += f"\n\nCURRENTLY SELECTED ACCOUNT: {state['account_id']} (Use this ID for tools automatically)."
    else:
        sys_prompt += "\n\nCURRENTLY SELECTED ACCOUNT: None. The user has not selected an account."

    # Remove any old SystemMessages and prepend the fresh one
    filtered_messages = [m for m in state["messages"] if not isinstance(m, SystemMessage)]
    messages = [SystemMessage(content=sys_prompt)] + filtered_messages

    # Retry with exponential backoff for transient API failures
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=10),
        reraise=True,
    )
    async def _invoke_with_retry():
        return await model.ainvoke(messages)

    try:
        response = await _invoke_with_retry()
    except Exception as e:
        logger.error(f"Gemini API call failed after retries: {e}")
        raise

    return {"messages": [response]}


# ---------------------------------------------------------------------------
# Conditional edge — decide whether to call tools or finish
# ---------------------------------------------------------------------------

def should_continue(state: AgentState) -> str:
    """Route to 'tools' if the last message has tool calls, else END."""
    last_message = state["messages"][-1]
    if hasattr(last_message, "tool_calls") and last_message.tool_calls:
        return "tools"
    return END


# ---------------------------------------------------------------------------
# Build the graph
# ---------------------------------------------------------------------------

def build_agent_graph():
    """
    Construct and compile the LangGraph agent.

    Graph topology (ReAct pattern):
        START → agent → (tool_calls?) → tools → agent → … → END
    """
    tool_node = ToolNode(ALL_TOOLS)

    graph = StateGraph(AgentState)
    graph.add_node("agent", agent_node)
    graph.add_node("tools", tool_node)

    graph.add_edge(START, "agent")
    graph.add_conditional_edges("agent", should_continue, {"tools": "tools", END: END})
    graph.add_edge("tools", "agent")

    return graph.compile()
