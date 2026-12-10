from chatbot import BookstoreBot, clean_and_fix_typos


def main():
    bot = BookstoreBot()
    assert bot.get_response("When do you open?")["intent"] == "store_hours"
    assert bot.get_response("What are your store hours?")["intent"] == "store_hours"
    assert bot.get_response("Can I return a book I ordered?")["intent"] == "return_policy"
    reply = bot.get_response("What are your opning hours?")
    assert reply["intent"] == "store_hours" and any("opning ->" in t for t in reply["typos"])
    reply = bot.get_response("What about Sundays?")
    assert reply["used_context"] and "10:00" in reply["reply"]
    assert bot.get_response("retunr policy")["intent"] == "return_policy"
    assert bot.get_response("Do you sell pizza?")["intent"] == "fallback"
    assert bot.context["last_topic"] is None
    assert bot.get_response("What about Sundays?")["intent"] == "fallback"
    assert bot.get_response("This is a shipwreck")["intent"] == "fallback"
    assert BookstoreBot().context["last_topic"] is None  # no cross-session memory
    assert clean_and_fix_typos("  HELLO!!!  ")[0] == "hello"
    print("PASS chatbot: priority, typos, boundaries, context, fallback, isolation")


if __name__ == "__main__":
    main()
