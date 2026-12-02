import logging, uuid
from langgraph.types import Command
from langgraph.errors import GraphRecursionError

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(message)s",
    handlers=[logging.FileHandler("team.log", encoding="utf-8"), logging.StreamHandler()],
)
from team import graph

print("Powerproductes.com AI Workforce Ready.")
print("Type a customer message, 'Owner:' for marketing drafts, 'new' to reset chat, or 'quit' to stop.")

session_id = str(uuid.uuid4())

while True:
    msg = input("\n> ").strip()
    if msg.lower() == "quit":
        break
    if msg.lower() == "new":
        session_id = str(uuid.uuid4())
        print("Bot: Started a fresh customer session.")
        continue
    if not msg:
        continue
    config = {"configurable": {"thread_id": session_id}, "recursion_limit": 15}
    try:
        result = graph.invoke({"message": msg, "done": [], "messages": [msg]}, config)
        if "__interrupt__" in result:
            o = result["__interrupt__"][0].value["order"]
            print(
                f"OWNER, approve? {o['name']} · {o['qty']} x {o['item']} · "
                f"{o['delivery_city']} · contractor={o['bulk_contractor']} · "
                f"[{o['spec_note']}] · Rs {o['total']}"
            )
            result = graph.invoke(Command(resume=input("yes / no: ")), config)
        print("Bot:", result.get("reply", "How can I help you with Powerproductes.com today?"))
        # Automatically start a fresh thread once an order is approved or declined
        if "approved" in result:
            session_id = str(uuid.uuid4())
    except GraphRecursionError:
        print("Bot: Sorry, that took longer than expected. Our store owner will reply to you personally.")
        session_id = str(uuid.uuid4())
    except Exception:
        logging.getLogger("team").exception("error")
        print("Bot: Sorry, something went wrong. Please try again.")