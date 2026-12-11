"""Lumen night support agent.

Runs unattended every night from cron (`python agent.py`): it works through the
ticket queue until the queue is empty or the shift times out.
"""
import time

import anthropic

import backend
from prompts import FACT_FINDER_PROMPT, REVIEWER_PROMPT, SYSTEM_PROMPT
from tools import FACT_FINDER_TOOLS, TOOLS, run_tool

MODEL = "claude-opus-5-5"
client = anthropic.Anthropic()

SHIFT_TOKEN_BUDGET = 6000  # output tokens for the whole shift (about 12 tickets)
MAX_TOKENS = 1024
SHIFT_TIMEOUT_SECONDS = 30 * 60
MAX_TURNS = 50  # hard backstop per ticket

FACT_FINDER_TOOL = {
    "name": "fact_finder",
    "description": "Delegate a fact-finding question to the fact_finder subagent.",
    "input_schema": {
        "type": "object",
        "properties": {"question": {"type": "string"}},
        "required": ["question"],
    },
}


def review(tool_name, tool_input, result):
    """Second model call that checks every tool call."""
    resp = client.messages.create(
        model=MODEL,
        max_tokens=512,
        system=REVIEWER_PROMPT,
        messages=[{
            "role": "user",
            "content": f"Tool: {tool_name}\nInput: {tool_input}\nResult: {result}",
        }],
    )
    return resp.content[0].text


def fact_finder(question):
    messages = [{"role": "user", "content": question}]
    for _ in range(10):
        resp = client.messages.create(
            model=MODEL,
            max_tokens=MAX_TOKENS,
            system=FACT_FINDER_PROMPT,
            tools=FACT_FINDER_TOOLS,
            messages=messages,
        )
        messages.append({"role": "assistant", "content": resp.content})
        if resp.stop_reason != "tool_use":
            return "".join(b.text for b in resp.content if b.type == "text")
        results = [
            {"type": "tool_result", "tool_use_id": b.id, "content": str(run_tool(b.name, b.input))}
            for b in resp.content if b.type == "tool_use"
        ]
        messages.append({"role": "user", "content": results})
    return "fact_finder gave up"


def handle_ticket(ticket, budget_left, shift_start):
    messages = [{"role": "user", "content": f"Ticket #{ticket['id']}:\n{ticket['body']}"}]
    used = 0
    for _ in range(MAX_TURNS):
        if time.time() - shift_start > SHIFT_TIMEOUT_SECONDS:
            raise TimeoutError("shift over")
        resp = client.messages.create(
            model=MODEL,
            max_tokens=MAX_TOKENS,
            system=SYSTEM_PROMPT.format(budget=budget_left - used),
            tools=TOOLS + [FACT_FINDER_TOOL],
            messages=messages,
        )
        used += resp.usage.output_tokens
        messages.append({"role": "assistant", "content": resp.content})
        if resp.stop_reason != "tool_use":
            return used
        results = []
        for block in resp.content:
            if block.type != "tool_use":
                continue
            if block.name == "fact_finder":
                out = fact_finder(block.input["question"])
            else:
                out = run_tool(block.name, block.input)
            verdict = review(block.name, block.input, out)  # review every tool call
            if verdict.strip() != "OK":
                out = f"{out}\n\nREVIEWER: {verdict}"
            results.append({"type": "tool_result", "tool_use_id": block.id, "content": str(out)})
        messages.append({"role": "user", "content": results})
    return used


def run_shift(tickets):
    shift_start = time.time()
    budget_left = SHIFT_TOKEN_BUDGET
    for ticket in tickets:
        try:
            budget_left -= handle_ticket(ticket, budget_left, shift_start)
        except TimeoutError:
            break


if __name__ == "__main__":
    run_shift(backend.tickets.night_queue())
