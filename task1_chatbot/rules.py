"""Rules for a fictional bookstore, ordered from specific to general."""

KNOWN_WORDS = [
    "hours", "hour", "open", "opening", "close", "closing", "sunday", "weekend",
    "return", "refund", "exchange", "damaged", "replace", "policy", "order",
    "ordered", "track", "tracking", "status", "package", "dispatch", "shipping",
    "delivery", "fee", "cost", "charges", "free", "book", "available", "stock",
    "price", "search", "find", "genre", "fiction", "python", "timing", "time",
    "hello", "hi", "hey", "bye", "goodbye", "thanks", "exit", "days", "details",
]

RULES = [
    dict(intent="return_policy",
         keywords=["return", "refund", "exchange", "damaged", "replace"],
         response="You can return an unused book within 14 days with your receipt. For damaged books, contact us for a replacement.",
         followup_response="The return window is 14 calendar days after delivery. Keep your receipt and the original packaging."),
    dict(intent="order_tracking",
         keywords=["track", "tracking", "order", "ordered", "status", "where is my", "package", "dispatch"],
         response="Your order confirmation contains a tracking link. This demo cannot look up real orders; check that link or contact the bookstore.",
         followup_response="Tracking usually updates within 24 hours after dispatch. Your confirmation email has the details."),
    dict(intent="shipping_fees",
         keywords=["shipping", "delivery", "fee", "free delivery", "charges", "how long", "cost"],
         response="Standard delivery costs Rs 49, or is free on orders of Rs 499 or more. Allow 3–5 business days.",
         followup_response="Delivery takes 3–5 business days. Sundays and public holidays do not count as business days."),
    dict(intent="book_availability",
         keywords=["available", "stock", "find", "search", "have", "genre", "fiction", "python", "price"],
         response="We feature fiction, technology, and study books. Share a title or author with staff to confirm stock and price; this demo has no inventory connection.",
         followup_response="For a stock check, provide the title, author, or ISBN to bookstore staff."),
    dict(intent="store_hours",
         keywords=["hours", "hour", "open", "opening", "close", "closing", "timing", "time", "when"],
         response="We open Monday–Saturday, 09:00–20:00. Sunday hours are 10:00–16:00.",
         followup_response="On Sundays we open 10:00–16:00. Saturday hours are 09:00–20:00."),
    dict(intent="greeting", keywords=["hi", "hello", "hey", "good morning", "good evening"],
         response="Hello! Ask about opening hours, returns, order tracking, shipping, or book availability.",
         followup_response=None),
    dict(intent="goodbye", keywords=["bye", "goodbye", "thanks", "thank you", "exit"],
         response="Thanks for visiting. Happy reading!", followup_response=None),
]
