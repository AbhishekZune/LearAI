"""
agent.py — Production-ready ReAct LangChain Agent via SAP AI Core (GPT-4o).

Features:
  - ReAct (Reasoning + Acting) pattern with LangChain's create_react_agent
  - Three tools: calculator | web_search | document_reader
  - Structured AgentResponse dataclass with full thought process
  - Automatic retry with exponential back-off
  - Rotating file + console logging
  - No external Hub dependency (prompt defined locally)

Usage:
    python agent.py                         # runs built-in demo questions
    python agent.py "What is 12 * 34?"      # single question via CLI arg
"""

import logging
import logging.handlers
import os
import sys
import time
import traceback
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Optional

from dotenv import load_dotenv
from gen_ai_hub.proxy.langchain.openai import ChatOpenAI
from langchain.agents import AgentExecutor, create_react_agent
from langchain.callbacks.base import BaseCallbackHandler
from langchain_core.agents import AgentAction, AgentFinish
from langchain_core.prompts import PromptTemplate

from tools import build_tools

# ─────────────────────────────────────────────────────────────
# LOGGING
# ─────────────────────────────────────────────────────────────

_LOG_DIR = Path(__file__).parent / "logs"
_LOG_DIR.mkdir(exist_ok=True)


def setup_logging(level: str = "INFO") -> logging.Logger:
    """
    Configure root logger with:
      - StreamHandler  → stdout (console)
      - RotatingFileHandler → logs/agent.log (10 MB × 5 backups)
    """
    root = logging.getLogger()
    # Guard: don't add duplicate handlers on repeated calls
    if root.handlers:
        return logging.getLogger(__name__)

    root.setLevel(getattr(logging, level.upper(), logging.INFO))

    fmt = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)-30s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # Console
    ch = logging.StreamHandler(sys.stdout)
    ch.setFormatter(fmt)
    root.addHandler(ch)

    # Rotating file
    fh = logging.handlers.RotatingFileHandler(
        _LOG_DIR / "agent.log",
        maxBytes=10 * 1024 * 1024,
        backupCount=5,
        encoding="utf-8",
    )
    fh.setFormatter(fmt)
    root.addHandler(fh)

    return logging.getLogger(__name__)


logger = setup_logging()


# ─────────────────────────────────────────────────────────────
# STRUCTURED OUTPUT
# ─────────────────────────────────────────────────────────────

@dataclass
class AgentResponse:
    """
    Structured result returned by run_agent().

    Fields:
        question          : The original input question.
        answer            : Final answer produced by the agent.
        thought_process   : Ordered list of Thought / Action / Observation steps.
        tools_used        : Unique tool names invoked during reasoning.
        execution_time_s  : Wall-clock time from first attempt to completion.
        attempts          : Number of attempts made (including retries).
        success           : True if the agent returned an answer without error.
        error             : Error message if success is False.
    """
    question:          str
    answer:            str
    thought_process:   list[str]       = field(default_factory=list)
    tools_used:        list[str]       = field(default_factory=list)
    execution_time_s:  float           = 0.0
    attempts:          int             = 1
    success:           bool            = True
    error:             Optional[str]   = None

    def to_dict(self) -> dict:
        """Return a plain dict (JSON-serialisable)."""
        return asdict(self)

    def pretty_print(self) -> None:
        """Human-readable console output."""
        sep = "=" * 70
        print(f"\n{sep}")
        print(f"  QUESTION  : {self.question}")
        print(f"  ANSWER    : {self.answer}")
        print(f"  SUCCESS   : {'+OK' if self.success else 'FAIL'} ({self.success})")
        print(f"  ATTEMPTS  : {self.attempts}")
        print(f"  EXEC TIME : {self.execution_time_s:.2f}s")
        if self.tools_used:
            print(f"  TOOLS     : {' → '.join(self.tools_used)}")
        if self.thought_process:
            print(f"\n  THOUGHT PROCESS ({len(self.thought_process)} steps):")
            for step in self.thought_process:
                # Indent multi-line observations
                lines = step.splitlines()
                print(f"    • {lines[0]}")
                for line in lines[1:]:
                    print(f"      {line}")
        if self.error:
            print(f"\n  ERROR     : {self.error}")
        print(sep + "\n")


# ─────────────────────────────────────────────────────────────
# CALLBACK HANDLER — real-time ReAct tracing
# ─────────────────────────────────────────────────────────────

class ReActTracer(BaseCallbackHandler):
    """
    Captures every Thought/Action/Observation cycle for structured output.
    Also logs each step at DEBUG level so it appears in agent.log.
    """

    def __init__(self) -> None:
        self.thoughts:   list[str] = []
        self.tools_used: list[str] = []

    def reset(self) -> None:
        self.thoughts.clear()
        self.tools_used.clear()

    def on_agent_action(self, action: AgentAction, **kwargs: Any) -> None:
        msg = f"[Action] {action.tool}  ←  {str(action.tool_input)[:200]}"
        self.thoughts.append(msg)
        if action.tool not in self.tools_used:
            self.tools_used.append(action.tool)
        logger.debug(msg)

    def on_tool_end(self, output: str, **kwargs: Any) -> None:
        preview = str(output)[:300] + ("..." if len(str(output)) > 300 else "")
        msg = f"[Observation] {preview}"
        self.thoughts.append(msg)
        logger.debug(msg)

    def on_tool_error(self, error: Exception, **kwargs: Any) -> None:
        msg = f"[Tool Error] {error}"
        self.thoughts.append(msg)
        logger.warning(msg)

    def on_agent_finish(self, finish: AgentFinish, **kwargs: Any) -> None:
        # Extract the last "Thought:" line before "Final Answer:"
        log_first_line = finish.log.strip().splitlines()[0] if finish.log else ""
        msg = f"[Final Thought] {log_first_line[:300]}"
        self.thoughts.append(msg)
        logger.debug(msg)


# ─────────────────────────────────────────────────────────────
# REACT PROMPT  (locally defined — no Hub network dependency)
# ─────────────────────────────────────────────────────────────

_REACT_TEMPLATE = """\
You are a highly capable AI assistant. Solve the user's question step-by-step \
using the available tools. Be concise, accurate, and always verify calculations.

Available tools:
{tools}

STRICT FORMAT — follow exactly:

Question: the input question you must answer
Thought: reason about what to do next
Action: the tool name (must be one of [{tool_names}])
Action Input: the exact input to pass to the tool
Observation: the tool's result
... (repeat Thought / Action / Action Input / Observation as needed)
Thought: I now know the final answer
Final Answer: the final answer to the original question

Begin!

Question: {input}
Thought:{agent_scratchpad}"""

_REACT_PROMPT = PromptTemplate.from_template(_REACT_TEMPLATE)


# ─────────────────────────────────────────────────────────────
# AGENT FACTORY
# ─────────────────────────────────────────────────────────────

def build_agent_executor(
    temperature:    float = 0.0,
    max_iterations: int   = 12,
    verbose:        bool  = False,
) -> AgentExecutor:
    """
    Construct a LangChain AgentExecutor backed by GPT-4o via SAP AI Core.

    Args:
        temperature:    LLM temperature (0.0 = deterministic, good for tools).
        max_iterations: Hard cap on ReAct loops before forced stop.
        verbose:        Pass True to print LangChain's internal chain logs.

    Returns:
        Configured AgentExecutor ready for .invoke().
    """
    load_dotenv()

    llm = ChatOpenAI(
        proxy_model_name="gpt-4o",
        temperature=temperature,
        max_tokens=2_000,
    )
    logger.info("LLM ready: GPT-4o via SAP AI Core")

    tools = build_tools()
    logger.info("Tools registered: %s", [t.name for t in tools])

    agent = create_react_agent(llm=llm, tools=tools, prompt=_REACT_PROMPT)

    return AgentExecutor(
        agent=agent,
        tools=tools,
        verbose=verbose,
        max_iterations=max_iterations,
        handle_parsing_errors=(
            "I could not parse the output correctly. "
            "Please follow the strict Thought/Action/Action Input/Observation/Final Answer format."
        ),
        return_intermediate_steps=True,
    )


# ─────────────────────────────────────────────────────────────
# MAIN RUN FUNCTION  (with retry logic)
# ─────────────────────────────────────────────────────────────

def run_agent(
    question:        str,
    max_retries:     int              = 3,
    retry_delay_s:   float            = 2.0,
    verbose:         bool             = False,
    executor:        AgentExecutor | None = None,
) -> AgentResponse:
    """
    Execute the ReAct agent on *question* with automatic retry on failure.

    Retry strategy: exponential back-off — delay doubles each attempt.
      Attempt 1 → immediate
      Attempt 2 → wait retry_delay_s seconds
      Attempt 3 → wait retry_delay_s * 2 seconds

    Args:
        question:      The user's question or task.
        max_retries:   Maximum total attempts (default 3).
        retry_delay_s: Base delay between retries in seconds (default 2).
        verbose:       Show LangChain verbose chain output (default False).

    Returns:
        AgentResponse with answer, thought process, tools used, and metadata.
    """
    divider = "─" * 60
    logger.info(divider)
    logger.info("NEW QUESTION: %s", question)

    if executor is None:
        executor = build_agent_executor(verbose=verbose)
    tracer = ReActTracer()
    start    = time.perf_counter()
    last_exc: Optional[Exception] = None

    for attempt in range(1, max_retries + 1):
        tracer.reset()
        logger.info("Attempt %d / %d", attempt, max_retries)

        try:
            result  = executor.invoke(
                {"input": question},
                config={"callbacks": [tracer]},
            )
            elapsed = time.perf_counter() - start

            # --- Build thought_process from intermediate_steps ---
            thought_process = _build_thought_process(
                result.get("intermediate_steps", []),
                tracer.thoughts,
            )

            answer = result.get("output", "").strip() or "No answer returned."
            logger.info(
                "Success in %.2fs | tools: %s | answer: %.120s",
                elapsed, tracer.tools_used, answer,
            )

            return AgentResponse(
                question=question,
                answer=answer,
                thought_process=thought_process,
                tools_used=list(tracer.tools_used),
                execution_time_s=round(elapsed, 3),
                attempts=attempt,
                success=True,
            )

        except Exception as exc:
            elapsed   = time.perf_counter() - start
            last_exc  = exc
            logger.warning(
                "Attempt %d failed (%.2fs): %s", attempt, elapsed, exc
            )
            logger.debug(traceback.format_exc())

            if attempt < max_retries:
                delay = retry_delay_s * (2 ** (attempt - 1))
                logger.info("Retrying in %.1fs ...", delay)
                time.sleep(delay)

    # All attempts exhausted
    elapsed = time.perf_counter() - start
    logger.error("All %d attempts failed. Last error: %s", max_retries, last_exc)

    return AgentResponse(
        question=question,
        answer="Unable to answer — all retry attempts failed.",
        thought_process=list(tracer.thoughts),
        tools_used=list(tracer.tools_used),
        execution_time_s=round(elapsed, 3),
        attempts=max_retries,
        success=False,
        error=str(last_exc),
    )


def _build_thought_process(
    intermediate_steps: list,
    tracer_thoughts:    list[str],
) -> list[str]:
    """
    Construct a clean ordered thought-process list from intermediate_steps.
    Falls back to tracer_thoughts if steps are empty (e.g. direct Final Answer).
    """
    if not intermediate_steps:
        return list(tracer_thoughts)

    steps = []
    for action, observation in intermediate_steps:
        # The action.log contains the full Thought+Action block from the LLM
        if hasattr(action, "log") and action.log:
            thought_block = action.log.strip()
            # Keep only the first 400 chars of the raw LLM thought
            steps.append(f"[Thought+Action] {thought_block[:400]}")
        steps.append(
            f"[Tool] {action.tool}({action.tool_input!r})"
        )
        obs_preview = str(observation)
        if len(obs_preview) > 400:
            obs_preview = obs_preview[:400] + "..."
        steps.append(f"[Observation] {obs_preview}")

    return steps


# ─────────────────────────────────────────────────────────────
# CLI ENTRY POINT
# ─────────────────────────────────────────────────────────────

_BANNER = """
======================================================================
  ReAct Agent - SAP AI Core / GPT-4o
  Tools: calculator | web_search | document_reader
----------------------------------------------------------------------
  Type your question and press Enter.
  Commands:  'quit' or 'exit' to stop  |  'help' for tips
======================================================================
"""

_HELP = """
Tips:
  - Math      : "What is (1024 * 768) / 4 + 512?"
  - Web        : "What is the latest version of LangChain?"
  - Document   : "Read company_report.pdf and summarise it."
  - Multi-step : "Read company_report.pdf, find the revenue,
                  then calculate growth % from 2022 to 2024."
  Type 'quit' to exit.
"""


def main() -> None:
    # If question(s) passed as CLI args, run them and exit
    if len(sys.argv) > 1:
        question = " ".join(sys.argv[1:])
        print(_BANNER)
        executor = build_agent_executor(verbose=False)
        response = run_agent(question, executor=executor)
        response.pretty_print()
        return

    # Interactive REPL loop
    print(_BANNER)
    executor = build_agent_executor(verbose=False)
    logger.info("Interactive mode started. Executor ready.")

    while True:
        try:
            question = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if not question:
            continue

        if question.lower() in ("quit", "exit", "q", "bye"):
            print("Goodbye!")
            break

        if question.lower() in ("help", "?"):
            print(_HELP)
            continue

        response = run_agent(question, executor=executor)
        response.pretty_print()


if __name__ == "__main__":
    main()
