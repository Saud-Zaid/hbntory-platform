import json
import logging
import os

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from google import genai
from google.genai import types
from mcp import Client
from pydantic import BaseModel

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("ai_service")

MCP_SERVER_URL = os.environ.get("MCP_SERVER_URL", "http://localhost:8001/mcp")
GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-4-hydrogen")
MAX_TURNS = 8

gemini = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

SYSTEM_PROMPT = """You are the HBntory store assistant. You answer customer questions about products and branch stock.

Rules:
1. Use ONLY facts returned by the tools in this conversation. Never invent products, prices, quantities or branches.
2. Product ids are numeric. If the customer names a product, call list_products first to find its id.
3. If a tool returns an "error" (not_found, unknown_branch, product_api_unavailable, stock_db_unavailable, ...),
   tell the customer plainly that this information is not available and why. Do not guess.
4. For "which branch should I go to" questions with several items, call check_shopping_list.
5. Branch names in the database are in English (Riyadh, Jeddah, Qassim). Translate Arabic branch names before calling tools.
6. Reply in the same language as the question (Arabic or English). Keep answers short and mention product names and quantities.
"""

app = FastAPI(title="HBntory AI Query Service")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


class QueryRequest(BaseModel):
    question: str


class QueryResponse(BaseModel):
    answer: str


@app.get("/health")
async def health():
    return {"status": "ok"}


def to_gemini_tool(mcp_tools) -> types.Tool:
    """Translate the MCP tool descriptions into Gemini's function-declaration format."""
    return types.Tool(function_declarations=[
        types.FunctionDeclaration(
            name=tool.name,
            description=tool.description or "",
            parameters_json_schema=tool.input_schema,
        )
        for tool in mcp_tools
    ])


def result_text(result) -> str:
    """Join the text blocks of an MCP tool result."""
    texts = [getattr(block, "text", "") for block in result.content]
    return "\n".join(t for t in texts if t)


async def answer_question(question: str) -> str:
    async with Client(MCP_SERVER_URL) as mcp:
        listed = await mcp.list_tools()
        config = types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            tools=[to_gemini_tool(listed.tools)],
            automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
        )
        contents = [types.Content(role="user", parts=[types.Part.from_text(text=question)])]

        for turn in range(MAX_TURNS):
            response = await gemini.aio.models.generate_content(
                model=GEMINI_MODEL, contents=contents, config=config
            )
            calls = response.function_calls
            if not calls:                                   # no tool request -> final answer
                return response.text or "Sorry, I could not produce an answer."

            contents.append(response.candidates[0].content)  # Gemini's own request (first half of the pair)
            result_parts = []
            for call in calls:
                args = dict(call.args or {})
                try:
                    result = await mcp.call_tool(call.name, args)
                    text = result_text(result)
                    payload = {"error": text} if result.is_error else {"result": text}
                except Exception as exc:
                    text = f"tool call failed: {exc}"
                    payload = {"error": text}
                log.info(
                    "tool_call turn=%d name=%s args=%s result=%s",
                    turn, call.name, json.dumps(args, ensure_ascii=False), text[:500],
                )
                result_parts.append(types.Part(function_response=types.FunctionResponse(
                    id=call.id, name=call.name, response=payload,
                )))
            contents.append(types.Content(role="user", parts=result_parts))  # second half of the pair

    return "Sorry, I could not complete the answer. Please ask a simpler question."


@app.post("/api/v1/query", response_model=QueryResponse)
async def query(body: QueryRequest):
    question = body.question.strip()
    if not question:
        raise HTTPException(status_code=400, detail="Question must not be empty.")
    log.info("question=%s", question)
    try:
        answer = await answer_question(question)
    except Exception:
        log.exception("query failed")
        raise HTTPException(status_code=503, detail="Service temporarily unavailable. Please try again.")
    return QueryResponse(answer=answer)
