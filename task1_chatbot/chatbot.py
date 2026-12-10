"""Token-boundary rules, conservative spelling fixes, and one-topic memory."""

from difflib import get_close_matches
import re

from rules import KNOWN_WORDS, RULES

FALLBACK = (
    "I can help with five topics. Try: ‘When do you open?’, ‘What is your return policy?’, "
    "‘How do I track my order?’, ‘What are the delivery fees?’, or ‘Is Python in stock?’"
)


def clean_and_fix_typos(text):
    text = re.sub(r"[^a-z0-9\s]", "", text.lower())
    fixed, typo_fixes = [], []
    for word in text.split():
        # Short words are too ambiguous to autocorrect safely.
        matches = get_close_matches(word, KNOWN_WORDS, n=1, cutoff=0.8) if len(word) >= 4 else []
        replacement = matches[0] if matches else word
        if replacement != word:
            typo_fixes.append(f"{word} -> {replacement}")
        fixed.append(replacement)
    return " ".join(fixed), typo_fixes


def contains_phrase(text, phrase):
    return re.search(r"\b" + re.escape(phrase) + r"\b", text) is not None


class BookstoreBot:
    def __init__(self):
        self.context = {"last_topic": None}

    def get_response(self, user_text):
        cleaned, typos = clean_and_fix_typos(user_text)
        for rule in RULES:
            if any(contains_phrase(cleaned, word) for word in rule["keywords"]):
                self.context["last_topic"] = rule["intent"]
                return dict(reply=rule["response"], intent=rule["intent"], typos=typos, used_context=False)
        cues = ["sunday", "weekend", "what about", "how many days", "more details"]
        if any(contains_phrase(cleaned, cue) for cue in cues):
            rule = next((r for r in RULES if r["intent"] == self.context["last_topic"]), None)
            if rule and rule["followup_response"]:
                return dict(reply=rule["followup_response"], intent=rule["intent"] + " (follow-up)",
                            typos=typos, used_context=True)
        self.context["last_topic"] = None
        return dict(reply=FALLBACK, intent="fallback", typos=typos, used_context=False)
