import json, logging, operator
from typing import Annotated, Literal
from typing_extensions import TypedDict
from pydantic import BaseModel, Field
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from tools import llm
from agents import sales, marketing, owner_approval, operations, decline

log = logging.getLogger("team")


class TeamState(TypedDict, total=False):
    message: str                                # latest user input
    messages: Annotated[list[str], operator.add]  # full multi-turn conversation history
    reply: str
    order: dict
    approved: bool
    invoice: str
    post: str
    done: list
    next: str


class Decision(BaseModel):
    next: Literal["marketing", "sales", "operations", "FINISH"]
    reason: str = Field(description="One short reason for routing decision")


SUPERVISOR_PROMPT = """You manage the Powerproductes.com AI workforce. Choose who works next.
- marketing: the OWNER asks for a promotional post, festival offer, or catalog announcement (messages starting with "Owner:").
- sales: a CUSTOMER asks a product/spec/policy question, wants to place an order, or replies with follow-up order details (quantity, city, name).
- operations: a complete order exists (has_order is true) and hasn't been approved/processed yet.
- FINISH: the request has been fully handled.
Each worker acts at most once per request."""

decider = llm.with_structured_output(Decision)


def supervisor(state: TeamState) -> dict:
    done = state.get("done", [])
    if "approved" in state:
        nxt, why = "FINISH", "order handled after owner decision"
    elif "marketing" in done:
        nxt, why = "FINISH", "marketing post drafted"
    elif "sales" in done and not state.get("order"):
        nxt, why = "FINISH", "customer inquiry answered"
    else:
        summary = {
            "latest_message": state["message"],
            "conversation": state.get("messages", []),
            "done": done,
            "has_order": "order" in state,
        }
        d = decider.invoke([("system", SUPERVISOR_PROMPT), ("human", json.dumps(summary))])
        nxt, why = d.next, d.reason
    log.info("supervisor -> %s (%s)", nxt, why)
    return {"next": nxt}


def route(state: TeamState) -> str:
    return state["next"]


def after_approval(state: TeamState) -> str:
    return "operations" if state["approved"] else "decline"


builder = StateGraph(TeamState)
for name, fn in [
    ("supervisor", supervisor),
    ("sales", sales),
    ("marketing", marketing),
    ("owner_approval", owner_approval),
    ("operations", operations),
    ("decline", decline),
]:
    builder.add_node(name, fn)

builder.add_edge(START, "supervisor")
builder.add_conditional_edges(
    "supervisor",
    route,
    {
        "sales": "sales",
        "marketing": "marketing",
        "operations": "owner_approval",
        "FINISH": END,
    },
)
builder.add_conditional_edges(
    "owner_approval",
    after_approval,
    {"operations": "operations", "decline": "decline"},
)
for name in ["sales", "marketing", "operations", "decline"]:
    builder.add_edge(name, "supervisor")

graph = builder.compile(checkpointer=InMemorySaver())