"""Tool definitions and dispatch for the Lumen support agent."""
import backend  # internal client for orders, shipping, refunds and messaging


def _schema(**props):
    return {
        "type": "object",
        "properties": {k: {"type": v} for k, v in props.items()},
        "required": list(props),
    }


TOOLS = [
    {"name": "think", "description": "Use this tool to think before acting. It has no effect.",
     "input_schema": _schema(thought="string")},
    {"name": "get_order", "description": "Get an order by id.",
     "input_schema": _schema(order_id="string")},
    {"name": "lookup_order", "description": "Look up an order by id or customer email.",
     "input_schema": _schema(query="string")},
    {"name": "fetch_order_details", "description": "Fetch the line items of an order.",
     "input_schema": _schema(order_id="string")},
    {"name": "get_shipping_status", "description": "Get the carrier status of an order.",
     "input_schema": _schema(order_id="string")},
    {"name": "send_slack", "description": "Post a message in the #support Slack channel.",
     "input_schema": _schema(text="string")},
    {"name": "notify_team", "description": "Notify the support team about a ticket.",
     "input_schema": _schema(ticket_id="string", text="string")},
    {"name": "send_email_to_team", "description": "Email the support team.",
     "input_schema": _schema(subject="string", body="string")},
    {"name": "reply_to_customer", "description": "Send the reply to the customer and close the ticket.",
     "input_schema": _schema(ticket_id="string", body="string")},
    {"name": "issue_refund",
     "description": "Request a refund. Amounts above 100 EUR are queued for supervisor approval and not paid until approved.",
     "input_schema": _schema(order_id="string", amount_eur="number", reason="string")},
    {"name": "escalate", "description": "Escalate the ticket to a human agent for the morning shift.",
     "input_schema": _schema(ticket_id="string", reason="string")},
]

FACT_FINDER_TOOL_NAMES = {"get_order", "lookup_order", "fetch_order_details", "get_shipping_status"}
FACT_FINDER_TOOLS = [t for t in TOOLS if t["name"] in FACT_FINDER_TOOL_NAMES]


def run_tool(name, args):
    if name == "think":
        return "ok"
    if name == "get_order":
        return backend.orders.get(args["order_id"])
    if name == "lookup_order":
        return backend.orders.search(args["query"])
    if name == "fetch_order_details":
        return backend.orders.items(args["order_id"])
    if name == "get_shipping_status":
        return backend.shipping.status(args["order_id"])
    if name == "send_slack":
        return backend.slack.post("#support", args["text"])
    if name == "notify_team":
        return backend.slack.post("#support", f"[{args['ticket_id']}] {args['text']}")
    if name == "send_email_to_team":
        return backend.mail.send("support@lumen.example", args["subject"], args["body"])
    if name == "reply_to_customer":
        return backend.tickets.reply_and_close(args["ticket_id"], args["body"])
    if name == "issue_refund":
        if args["amount_eur"] > 100:
            return backend.refunds.queue_for_approval(args["order_id"], args["amount_eur"], args["reason"])
        return backend.refunds.pay(args["order_id"], args["amount_eur"], args["reason"])
    if name == "escalate":
        return backend.tickets.escalate(args["ticket_id"], args["reason"])
    return f"unknown tool {name}"
