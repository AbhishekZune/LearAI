from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import os
import json
import logging
import asyncio
from dotenv import load_dotenv

# MCP Imports
from mcp import ClientSession
try:
    from mcp.client.streamable_http import streamablehttp_client as streamable_http_client
except ImportError:
    streamable_http_client = None

# Load .env
load_dotenv()

# Setup Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("sap-api")

app = FastAPI(title="SAP Query API")

# Configuration
SAP_DOCS_URL = "https://mcp-sap-docs.marianzeis.de/mcp"


class QueryRequest(BaseModel):
    query: str


class QueryResponse(BaseModel):
    answer: str  # Summarized answer
    source_url: str
    raw_snippet: str


async def summarize_content(content: str) -> str:
    """
    Summarizes content using your preferred LLM.

    Currently implemented as a simple passthrough to avoid extra dependencies.
    Replace this with a direct OpenAI/Anthropic/Bedrock client if needed.
    """
    # TODO: plug in your LLM here (e.g., OpenAI/Anthropic SDK directly)
    return content[:500]


@app.post("/query", response_model=QueryResponse)
async def query_sap(request: QueryRequest):
    if not streamable_http_client:
        raise HTTPException(
            status_code=500,
            detail="mcp.client.streamable_http not available"
        )

    try:
        async with streamable_http_client(SAP_DOCS_URL) as (read_stream, write_stream, _):
            async with ClientSession(read_stream, write_stream) as session:
                await session.initialize()

                # Tool Selection Logic
                tools = await session.list_tools()
                tool_names = [t.name for t in tools.tools]

                search_tool = (
                    "sap_help_search"
                    if "sap_help_search" in tool_names
                    else "search"
                    if "search" in tool_names
                    else "sap_community_search"
                    if "sap_community_search" in tool_names
                    else next((n for n in tool_names if "search" in n), "sap_docs_search")
                )

                #try with fetch

                # Perform Search
                result = await session.call_tool(
                    search_tool,
                    arguments={"query": request.query, "top_k": 3},
                )

                if not result.content:
                    return QueryResponse(
                        answer="No results found.",
                        source_url="",
                        raw_snippet="",
                    )

                # Parse First Result
                first_content = result.content[0]
                text_content = (
                    first_content.text
                    if getattr(first_content, "type", "") == "text"
                    else ""
                )

                try:
                    data = json.loads(text_content)
                    items = data.get("results", data) if isinstance(data, dict) else data
                    if isinstance(items, list) and len(items) > 0:
                        top_item = items[0]
                        url = top_item.get("url", "")
                        snippet = (
                            top_item.get("snippet")
                            or top_item.get("description")
                            or top_item.get("title")
                            or ""
                        )
                    else:
                        url = ""
                        snippet = text_content[:500]
                except json.JSONDecodeError:
                    url = ""
                    snippet = text_content[:500]

                # Summarization (currently simple passthrough)
                summary = await summarize_content(snippet)

                return QueryResponse(
                    answer=summary,
                    source_url=url,
                    raw_snippet=snippet,
                )

    except Exception as e:
        logger.error(f"Error processing query: {e}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)