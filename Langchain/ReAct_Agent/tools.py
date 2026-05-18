"""
tools.py — Tool definitions for the ReAct LangChain Agent.

Provides three tools:
  - calculator    : safe arithmetic evaluation (no eval/exec)
  - web_search    : DuckDuckGo-powered internet search
  - document_reader: reads PDF / TXT / MD / CSV files
"""
import ast
import logging
import operator
from pathlib import Path
from typing import Union

import fitz           # PyMuPDF
import pypdf
from langchain.tools import Tool
from langchain_community.tools import DuckDuckGoSearchRun

logger = logging.getLogger(__name__)

# ─────────────────────────────────────────────────────────────
# 1. CALCULATOR TOOL
# ─────────────────────────────────────────────────────────────

_SAFE_OPS = {
    ast.Add:      operator.add,
    ast.Sub:      operator.sub,
    ast.Mult:     operator.mul,
    ast.Div:      operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Pow:      operator.pow,
    ast.Mod:      operator.mod,
    ast.USub:     operator.neg,
    ast.UAdd:     operator.pos,
}


def _eval_node(node: ast.AST) -> Union[int, float]:
    """Walk an AST expression, allowing only numeric literals and safe ops."""
    if isinstance(node, ast.Expression):
        return _eval_node(node.body)

    if isinstance(node, ast.Constant):
        if not isinstance(node.value, (int, float)):
            raise ValueError(f"Non-numeric constant: {node.value!r}")
        return node.value

    if isinstance(node, ast.BinOp):
        op_type = type(node.op)
        if op_type not in _SAFE_OPS:
            raise ValueError(f"Unsupported operator: {type(node.op).__name__}")
        left  = _eval_node(node.left)
        right = _eval_node(node.right)
        if op_type in (ast.Div, ast.FloorDiv) and right == 0:
            raise ZeroDivisionError("Division by zero")
        return _SAFE_OPS[op_type](left, right)

    if isinstance(node, ast.UnaryOp):
        op_type = type(node.op)
        if op_type not in _SAFE_OPS:
            raise ValueError(f"Unsupported unary operator: {type(node.op).__name__}")
        return _SAFE_OPS[op_type](_eval_node(node.operand))

    raise ValueError(f"Unsupported expression node: {type(node).__name__}")


def calculator(expression: str) -> str:
    """
    Safely evaluate an arithmetic expression.
    Supports: +  -  *  /  //  %  **  and parentheses.
    Never uses eval() or exec().

    Examples:
        "2 + 2"           → "4"
        "(10 + 5) * 3"    → "45"
        "2 ** 10"         → "1024"
        "100 / 0"         → Error: Division by zero
    """
    logger.debug("calculator input: %r", expression)
    expression = expression.strip()

    # Reject obvious injection attempts
    forbidden = ["import", "exec", "eval", "open", "__", "os", "sys"]
    for keyword in forbidden:
        if keyword in expression.lower():
            return f"Error: Expression contains forbidden keyword '{keyword}'"

    try:
        tree   = ast.parse(expression, mode="eval")
        result = _eval_node(tree)
        # Return int when there's no fractional part
        if isinstance(result, float) and result.is_integer():
            result = int(result)
        logger.info("calculator: %s = %s", expression, result)
        return str(result)
    except ZeroDivisionError:
        return "Error: Division by zero"
    except (ValueError, SyntaxError) as exc:
        return f"Error: {exc}"
    except OverflowError:
        return "Error: Result is too large to compute"
    except Exception as exc:
        logger.error("calculator unexpected error: %s", exc)
        return f"Error: Could not evaluate expression — {exc}"


# ─────────────────────────────────────────────────────────────
# 2. WEB SEARCH TOOL
# ─────────────────────────────────────────────────────────────

_ddg = DuckDuckGoSearchRun()


def web_search(query: str) -> str:
    """
    Search the internet using DuckDuckGo and return a summary of results.
    Use this for current events, facts, prices, news, or any live information.

    Input: a concise search query string.
    """
    logger.debug("web_search query: %r", query)
    query = query.strip()
    if not query:
        return "Error: Search query cannot be empty."
    if len(query) > 500:
        query = query[:500]
        logger.warning("web_search: query truncated to 500 chars")
    try:
        result = _ddg.run(query)
        if not result or not result.strip():
            return "No results found for the given query."
        logger.info("web_search: '%s' → %d chars returned", query, len(result))
        return result
    except Exception as exc:
        logger.error("web_search error for '%s': %s", query, exc)
        return f"Error: Web search failed — {exc}"


# ─────────────────────────────────────────────────────────────
# 3. DOCUMENT READER TOOL
# ─────────────────────────────────────────────────────────────

_DATA_DIR = Path(__file__).parent / "data"
MAX_CHARS  = 5_000  # Truncation limit to protect LLM context window


def _read_pdf(path: Path) -> str:
    """Extract text from a PDF. Uses PyMuPDF first, falls back to pypdf."""
    # Primary: PyMuPDF (better layout reconstruction)
    try:
        doc    = fitz.open(str(path))
        chunks = []
        for i, page in enumerate(doc, 1):
            text = page.get_text().strip()
            if text:
                chunks.append(f"--- Page {i} ---\n{text}")
        doc.close()
        if chunks:
            return "\n\n".join(chunks)
    except Exception as fitz_err:
        logger.warning("PyMuPDF failed (%s), trying pypdf fallback", fitz_err)

    # Fallback: pypdf
    reader = pypdf.PdfReader(str(path))
    chunks = []
    for i, page in enumerate(reader.pages, 1):
        text = (page.extract_text() or "").strip()
        if text:
            chunks.append(f"--- Page {i} ---\n{text}")
    return "\n\n".join(chunks)


def document_reader(file_path: str) -> str:
    """
    Read and return text content from a local file.
    Supported formats: .pdf  .txt  .md  .csv

    Input: file name (e.g. 'company_report.pdf') or full path.
    Files in the 'data/' directory are found automatically by name.
    """
    logger.debug("document_reader input: %r", file_path)
    path = Path(file_path.strip())

    # Auto-resolve: try data/ directory if the bare name was given
    if not path.exists() and not path.is_absolute():
        candidate = _DATA_DIR / path.name
        if candidate.exists():
            path = candidate

    if not path.exists():
        logger.warning("document_reader: file not found — %s", path)
        return (
            f"Error: File '{file_path}' not found. "
            f"Available files in data/: {_list_data_files()}"
        )

    suffix = path.suffix.lower()
    supported = {".pdf", ".txt", ".md", ".csv"}
    if suffix not in supported:
        return (
            f"Error: Unsupported file type '{suffix}'. "
            f"Supported types: {', '.join(sorted(supported))}"
        )

    try:
        if suffix == ".pdf":
            text = _read_pdf(path)
        else:
            text = path.read_text(encoding="utf-8", errors="replace")

        if not text.strip():
            return "Warning: The file exists but appears to be empty."

        logger.info(
            "document_reader: read %d chars from '%s'", len(text), path.name
        )

        if len(text) > MAX_CHARS:
            text = (
                text[:MAX_CHARS]
                + f"\n\n[Content truncated — {len(text) - MAX_CHARS} chars omitted]"
            )
        return text

    except Exception as exc:
        logger.error("document_reader error for '%s': %s", path, exc)
        return f"Error: Could not read file '{path.name}' — {exc}"


def _list_data_files() -> str:
    """Return a comma-separated list of files available in data/."""
    if not _DATA_DIR.exists():
        return "(data directory not found)"
    files = [f.name for f in _DATA_DIR.iterdir() if f.is_file()]
    return ", ".join(files) if files else "(no files found)"


# ─────────────────────────────────────────────────────────────
# TOOL REGISTRY
# ─────────────────────────────────────────────────────────────

def build_tools() -> list[Tool]:
    """Build and return the three LangChain Tool objects."""
    return [
        Tool(
            name="calculator",
            func=calculator,
            description=(
                "Evaluate arithmetic expressions. "
                "Input MUST be a pure math expression such as '(10 + 5) * 3 / 2' or '2 ** 10'. "
                "Supports: +, -, *, /, //, %, **. "
                "Do NOT pass text, only numbers and operators."
            ),
        ),
        Tool(
            name="web_search",
            func=web_search,
            description=(
                "Search the internet for up-to-date information, facts, news, or any topic. "
                "Input should be a concise, specific search query. "
                "Use this when you need current data not in your training knowledge."
            ),
        ),
        Tool(
            name="document_reader",
            func=document_reader,
            description=(
                "Read text content from a local file (PDF, TXT, MD, or CSV). "
                "Input should be the file name (e.g. 'company_report.pdf') or full path. "
                "Use this to extract information from documents."
            ),
        ),
    ]
