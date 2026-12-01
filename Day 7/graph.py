from typing import Literal
from typing_extensions import TypedDict
from pydantic import BaseModel, Field
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import interrupt
from tools import llm, CATALOG, SPEC_NOTES, save_order

class Order(BaseModel):
    """Extract an electrical product order from a Powerproductes.com customer message.
    Catalog guide:
    - 'V GUARD GLADO 400 ORO IMPACT 1200MM': V-Guard Glado 400 1200mm ceiling fan
    - 'V GUARD GLADO PRIME TITANIUM ROSE': V-Guard Glado Prime Titanium Rose 1200mm ceiling fan
    - 'V GUARD 3LT VALCO ELECTRIC WATER HEATER WITH PIPES': V-Guard 3L electric geyser / water heater
    - 'V GUARD 1 SQMM PVC WIRE 90 METERS': V-Guard 1 sqmm PVC wire coil (90m)
    - 'Hager Mcb 10A 10KA': Hager 10A 10kA MCB circuit breaker
    - 'Hager Mcb 20A 10Ka': Hager 20A 10kA MCB circuit breaker
    - 'Osram Led 0.5w Yellow B22d': Osram 0.5W yellow B22d LED bulb
    """
    name: str = Field(description="Customer's first name")
    item: Literal[
        "V GUARD GLADO 400 ORO IMPACT 1200MM",
        "V GUARD 3LT VALCO ELECTRIC WATER HEATER WITH PIPES",
        "V GUARD 1 SQMM PVC WIRE 90 METERS",
        "Hager Mcb 10A 10KA",
        "Hager Mcb 20A 10Ka",
        "V GUARD GLADO PRIME TITANIUM ROSE",
        "Osram Led 0.5w Yellow B22d",
    ] = Field(description="Exact matching Powerproductes catalog SKU from the catalog guide")
    qty: int = Field(description="How many units", ge=1)
    delivery_city: str = Field(description="Delivery city or location as the customer said it")
    bulk_contractor: bool = Field(description="True if the customer asked for contractor/bulk order or GST invoice")

class StoreState(TypedDict, total=False):
    message: str
    order: dict
    approved: bool
    reply: str

extractor = llm.with_structured_output(Order)

def sales(state: StoreState) -> dict:                   # Spec & Quote Agent: prepare a draft
    order = extractor.invoke(state["message"])
    return {
        "order": {
            **order.model_dump(),
            "spec_note": SPEC_NOTES[order.item],
            "total": CATALOG[order.item] * order.qty,
        }
    }

def owner_approval(state: StoreState) -> dict:          # pause and ask the Powerproductes store owner
    decision = interrupt({"question": "Approve this Powerproductes order?", "order": state["order"]})
    return {"approved": str(decision).strip().lower() in ("yes", "y")}

def operations(state: StoreState) -> dict:              # Operations: save only after a yes
    o = state["order"]
    save_order(o)
    return {
        "reply": (
            f"Confirmed, {o['name']}! {o['qty']} x {o['item']} ({o['spec_note']}) "
            f"for delivery to {o['delivery_city']}, Rs {o['total']}."
        )
    }

def decline(state: StoreState) -> dict:
    return {"reply": "Sorry, we can't confirm this Powerproductes order right now. Our team will contact you shortly."}

def after_approval(state: StoreState) -> str:
    return "operations" if state["approved"] else "decline"

builder = StateGraph(StoreState)
builder.add_node("sales", sales)
builder.add_node("owner_approval", owner_approval)
builder.add_node("operations", operations)
builder.add_node("decline", decline)
builder.add_edge(START, "sales")
builder.add_edge("sales", "owner_approval")
builder.add_conditional_edges("owner_approval", after_approval,
                              {"operations": "operations", "decline": "decline"})
builder.add_edge("operations", END)
builder.add_edge("decline", END)
graph = builder.compile(checkpointer=InMemorySaver())