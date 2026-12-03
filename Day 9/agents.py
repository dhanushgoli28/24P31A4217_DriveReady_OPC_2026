import logging, os
from typing import Literal, Optional
from pydantic import BaseModel, Field
from langchain.agents import create_agent
from langgraph.types import interrupt
from tools import llm, CATALOG, SPEC_NOTES, get_price, is_open, search_faq, save_order, send_email

log = logging.getLogger("team")


class Order(BaseModel):
    """Structured electrical order extracted from a Powerproductes.com customer message."""
    name: str = Field(description="Customer's first name")
    item: Literal[
        "v-guard glado 1200mm ceiling fan",
        "v-guard 3lt valco water heater",
        "v-guard 1 sqmm pvc wire 90m",
        "hager mcb 10a",
        "hager mcb 20a",
        "osram 0.5w yellow led bulb",
    ] = Field(description="Exact matching catalog item")
    qty: int = Field(description="How many units", ge=1)
    delivery_city: str = Field(description="Delivery city as mentioned by the customer")
    bulk_contractor: bool = Field(
        default=False,
        description="True if customer mentions contractor, bulk order, or GST invoice",
    )


class OrderCheck(BaseModel):
    complete: bool = Field(
        description="True ONLY if customer name, catalog item, quantity, and delivery city are ALL present"
    )
    order: Optional[Order] = Field(default=None, description="Fill only when complete is True")


SALES_PROMPT = """You are Sales & Technical Spec Support for Powerproductes.com.
Use get_price, is_open, and search_faq; never guess prices, policies, or MCB ratings.
If the customer wants to order, ensure you have name, item, quantity, and delivery city; ask for anything missing.
When an order is complete, state the total, electrical safety note, and that the store owner will confirm it. Under 60 words."""

CHECKER_PROMPT = (
    "Extract electrical order details from the conversation. "
    "If the user is only asking a question or if name, item, qty, or delivery_city is missing, "
    "return complete=False and order=None."
)

sales_agent = create_agent(
    model=llm,
    tools=[get_price, is_open, search_faq],
    system_prompt=SALES_PROMPT,
)
checker = llm.with_structured_output(OrderCheck)


def sales(state: dict) -> dict:
    convo = "\n".join(state.get("messages", [state["message"]]))
    result = sales_agent.invoke({"messages": [{"role": "user", "content": convo}]})
    update = {
        "reply": result["messages"][-1].content,
        "done": state.get("done", []) + ["sales"],
    }
    try:
        check = checker.invoke([
            ("system", CHECKER_PROMPT),
            ("human", convo),
        ])
        if check and check.complete and check.order:
            o = check.order.model_dump()
            o["total"] = CATALOG[o["item"]] * o["qty"]
            o["spec_note"] = SPEC_NOTES.get(o["item"], "")
            update["order"] = o
    except Exception as e:
        log.warning("sales: order extraction skipped (%s)", e)
    log.info("sales: order=%s", update.get("order"))
    return update


def marketing(state: dict) -> dict:
    post = llm.invoke([
        (
            "system",
            "You write crisp, high-converting promotional posts for Powerproductes.com "
            "(Indian electrical & appliances store). Under 45 words. Never invent prices or discounts not given by the owner.",
        ),
        ("human", state["message"]),
    ]).content
    log.info("marketing: draft post written")
    return {
        "post": post,
        "reply": "Draft post for owner review:\n" + post,
        "done": state.get("done", []) + ["marketing"],
    }


def owner_approval(state: dict) -> dict:
    decision = interrupt({"question": "Approve this Powerproductes order?", "order": state["order"]})
    approved = str(decision).strip().lower() in ("yes", "y")
    log.info("owner_approval: approved=%s", approved)
    return {"approved": approved}


def operations(state: dict) -> dict:
    o = state["order"]
    save_order(o)
    invoice = (
        f"INVOICE · Powerproductes.com\n"
        f"{o['name']} · {o['qty']} x {o['item']} · City: {o['delivery_city']}\n"
        f"Contractor/GST: {'Yes' if o['bulk_contractor'] else 'No'} · Spec: {o['spec_note']}\n"
        f"Total: Rs {o['total']}"
    )
    send_email(
        os.environ.get("OWNER_EMAIL", ""),
        f"Invoice: {o['name']} · Rs {o['total']}",
        invoice,
    )
    log.info("operations: saved and invoiced Rs %s", o["total"])
    return {
        "invoice": invoice,
        "reply": f"Confirmed, {o['name']}!\n{invoice}",
        "done": state.get("done", []) + ["operations"],
    }


def decline(state: dict) -> dict:
    log.info("decline: owner declined order")
    return {
        "reply": "Sorry, we can't confirm this Powerproductes order right now. Our store team will contact you shortly.",
        "done": state.get("done", []) + ["decline"],
    }