from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import os
import json
import logging
import asyncio
from dotenv import load_dotenv

# SAP GenAI Hub Imports
from gen_ai_hub.proxy import set_proxy_version
from gen_ai_hub.proxy.langchain.openai import ChatOpenAI
from gen_ai_hub.proxy.core.proxy_clients import get_proxy_client
from langchain.schema import SystemMessage, HumanMessage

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

# Initialize SAP GenAI Hub
if os.getenv("AICORE_AUTH_URL"):
    try:
        proxy_client = get_proxy_client('gen-ai-hub')
        set_proxy_version('gen-ai-hub')
        chat_llm = ChatOpenAI(
            proxy_model_name='gpt-4o-mini', 
            proxy_client=proxy_client,
            streaming=True
        )
        logger.info("SAP GenAI Hub initialized successfully.")
    except Exception as e:
        logger.error(f"Failed to initialize SAP GenAI Hub: {e}")
        chat_llm = None
else:
    logger.warning("AICORE credentials missing. Summarization disabled.")
    chat_llm = None

class QueryRequest(BaseModel):
    query: str

class QueryResponse(BaseModel):
    answer: str  # Summarized answer
    source_url: str
    raw_snippet: str

async def summarize_content(content: str):
    """Summarizes content using SAP GenAI Hub."""
    if not chat_llm:
        return "Summarization unavailable."

    messages = [
        SystemMessage(content="You are a helpful assistant. Summarize the following SAP documentation snippet in 2-3 bullet points."),
        HumanMessage(content=content[:4000]) # Truncate to avoid context limits
    ]

    try:
        response = await chat_llm.ainvoke(messages)
        return response.content
    except Exception as e:
        logger.error(f"Summarization failed: {e}")
        return f"Summarization failed: {e}"

@app.post("/query", response_model=QueryResponse)
async def query_sap(request: QueryRequest):
    if not streamable_http_client:
        raise HTTPException(status_code=500, detail="mcp.client.streamable_http not available")

    try:
        async with streamable_http_client(SAP_DOCS_URL) as (read_stream, write_stream, _):
            async with ClientSession(read_stream, write_stream) as session:
                await session.initialize()
                
                # Tool Selection Logic
                tools = await session.list_tools()
                tool_names = [t.name for t in tools.tools]
                search_tool = "sap_help_search" if "sap_help_search" in tool_names else \
                              "search" if "search" in tool_names else \
                              "sap_community_search" if "sap_community_search" in tool_names else \
                              next((n for n in tool_names if "search" in n), "sap_docs_search")

                # Perform Search
                result = await session.call_tool(search_tool, arguments={"query": request.query, "top_k": 3})
                
                if not result.content:
                    return QueryResponse(answer="No results found.", source_url="", raw_snippet="")

                # Parse First Result
                first_content = result.content[0]
                text_content = first_content.text if first_content.type == "text" else ""
                
                try:
                    data = json.loads(text_content)
                    items = data.get("results", data) if isinstance(data, dict) else data
                    if isinstance(items, list) and len(items) > 0:
                        top_item = items[0]
                        url = top_item.get("url", "")
                        snippet = top_item.get("snippet") or top_item.get("description") or top_item.get("title") or ""
                    else:
                        url = ""
                        snippet = text_content[:500]
                except json.JSONDecodeError:
                    url = ""
                    snippet = text_content[:500]

                # Summarization
                summary = await summarize_content(snippet)
                
                return QueryResponse(
                    answer=summary,
                    source_url=url,
                    raw_snippet=snippet
                )

    except Exception as e:
        logger.error(f"Error processing query: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
