"""Chat router — SSE streaming endpoint for the LangGraph banking agent."""

import json
import asyncio
import logging
from fastapi import APIRouter, Request
from sse_starlette.sse import EventSourceResponse
from langchain_core.messages import HumanMessage, AIMessageChunk

from models.schemas import ChatRequest
from services.guardrails import Guardrails

logger = logging.getLogger(__name__)

router = APIRouter()


async def _stream_agent(request: Request, chat_request: ChatRequest):
    """
    Async generator that drives the LangGraph agent and yields SSE events.

    Event types:
        status      – "Thinking…" indicator
        tool_call   – agent decided to call a tool
        tool_result – tool execution result
        token       – streamed response token
        done        – final assembled response
        error       – something went wrong
    """
    graph = request.app.state.agent_graph

    # --- Input guardrails ---
    rejection = Guardrails.validate_input(chat_request.message)
    if rejection:
        yield {"event": "done", "data": json.dumps({"type": "done", "full_response": rejection})}
        return

    # --- Build message list from history ---
    messages = []
    for msg in chat_request.history:
        if msg.role == "user":
            messages.append(HumanMessage(content=msg.content))
        else:
            from langchain_core.messages import AIMessage
            messages.append(AIMessage(content=msg.content))
    messages.append(HumanMessage(content=chat_request.message))

    input_state = {
        "messages": messages,
        "account_id": chat_request.account_id,
    }

    yield {
        "event": "status",
        "data": json.dumps({"type": "status", "content": "Analysing your request…"}),
    }

    try:
        full_response = ""
        async for event in graph.astream_events(input_state, version="v2"):
            kind = event.get("event")

            # --- Tool call initiated ---
            if kind == "on_tool_start":
                tool_name = event.get("name", "unknown")
                tool_input = event.get("data", {}).get("input", {})
                yield {
                    "event": "tool_call",
                    "data": json.dumps({
                        "type": "tool_call",
                        "name": tool_name,
                        "args": tool_input,
                    }),
                }

            # --- Tool call completed ---
            elif kind == "on_tool_end":
                tool_name = event.get("name", "unknown")
                tool_output = event.get("data", {}).get("output", "")
                # Tool output can be a ToolMessage; convert to string
                output_str = str(tool_output) if not isinstance(tool_output, str) else tool_output
                yield {
                    "event": "tool_result",
                    "data": json.dumps({
                        "type": "tool_result",
                        "name": tool_name,
                        "result": output_str[:1000],  # cap size for SSE
                    }),
                }

            # --- Streamed tokens from the LLM ---
            elif kind == "on_chat_model_stream":
                chunk = event.get("data", {}).get("chunk")
                if chunk and isinstance(chunk, AIMessageChunk):
                    token = chunk.content
                    if token and isinstance(token, str):
                        full_response += token
                        yield {
                            "event": "token",
                            "data": json.dumps({"type": "token", "content": token}),
                        }

        # --- Output guardrails ---
        if full_response:
            full_response = Guardrails.apply_output_guardrails(full_response)

        yield {
            "event": "done",
            "data": json.dumps({"type": "done", "full_response": full_response}),
        }

    except Exception as exc:
        logger.exception(f"Agent streaming error: {exc}")
        yield {
            "event": "error",
            "data": json.dumps({"type": "error", "content": str(exc)}),
        }


@router.post("/")
async def chat_stream(request: Request, chat_request: ChatRequest):
    """
    POST /api/chat — streams the agent's response as Server-Sent Events.

    The frontend connects with EventSource and receives real-time updates
    as the agent thinks, calls tools, and generates its reply.
    """
    return EventSourceResponse(_stream_agent(request, chat_request))
