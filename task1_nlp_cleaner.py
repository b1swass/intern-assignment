"""Task 1: clean noisy helpdesk tickets and run basic NLP preprocessing.

Run from the project root with:
    python task1_nlp_cleaner.py
"""

import json
import re
from collections import Counter
from pathlib import Path

# Paths are resolved relative to this file so the script also works when it is
# launched from a different working directory.
DATA_DIR = Path(__file__).resolve().parent / "data"
INPUT_FILE = DATA_DIR / "support_tickets.json"
OUTPUT_FILE = DATA_DIR / "cleaned_tickets.json"

# Common English stop words. Kept small and explicit because the assignment
# asks for a predefined list instead of a full NLP-library stop-word corpus.
STOP_WORDS = {
    "the", "is", "on", "and", "do", "i", "my",
    "to", "from", "or", "can", "how", "what",
    "after",
}

# Very small suffix rules used for the optional stemming bonus. They are
# intentionally conservative so normal words are not mangled.
SUFFIX_RULES = (
    ("ies", "y"),   # policies -> policy
    ("ing", ""),    # flickering -> flicker
    ("ed", ""),     # updated -> updat
    ("s", ""),      # windows -> window, employees -> employee
)


def clean_tickets(tickets):
    """Remove duplicates, invalid queries, HTML tags and extra whitespace.

    Duplicates are detected by ``ticket_id`` and the first occurrence wins.
    Tickets whose query is missing, empty, or whitespace-only are dropped.
    """
    cleaned_tickets = []
    seen_ticket_ids = set()

    for ticket in tickets:
        ticket_id = ticket.get("ticket_id")

        # Skip duplicate tickets (keep the first occurrence).
        if ticket_id in seen_ticket_ids:
            continue
        seen_ticket_ids.add(ticket_id)

        query = ticket.get("query")

        # Skip None, empty, or whitespace-only queries.
        if not isinstance(query, str) or not query.strip():
            continue

        # Remove HTML tags (e.g. <br>) and normalise whitespace.
        query = re.sub(r"<[^>]+>", " ", query)
        query = " ".join(query.split())

        cleaned_ticket = ticket.copy()
        cleaned_ticket["query"] = query
        cleaned_tickets.append(cleaned_ticket)

    return cleaned_tickets


def stem_word(word):
    """Apply light rule-based stemming to a single word.

    This is the optional +2 bonus. It only strips a suffix when the remaining
    stem would still be at least three characters long.
    """
    if len(word) <= 3:
        return word

    for suffix, replacement in SUFFIX_RULES:
        # Protect words ending in "ss" (e.g. "business", "address") from being
        # reduced to an incorrect stem.
        if suffix == "s" and word.endswith("ss"):
            continue

        if word.endswith(suffix) and len(word) - len(suffix) >= 3:
            return word[: -len(suffix)] + replacement

    return word


def preprocess_text(text):
    """Lowercase, remove punctuation, tokenize, remove stop words, stem."""
    text = text.lower()

    # Keep only alphanumeric words. Replacing punctuation with a space means
    # hyphenated text such as "Wi-Fi" becomes two tokens ("wi", "fi").
    text = re.sub(r"[^a-z0-9\s]", " ", text)

    tokens = text.split()

    filtered_tokens = [word for word in tokens if word not in STOP_WORDS]

    # Optional bonus: apply simple suffix-based stemming.
    return [stem_word(word) for word in filtered_tokens]


def analyze_tickets(cleaned_tickets):
    """Count categories/keywords and save tokenized tickets as JSON."""
    category_counts = Counter()
    keyword_counts = Counter()
    processed_tickets = []

    for ticket in cleaned_tickets:
        category_counts[ticket["category"]] += 1

        tokens = preprocess_text(ticket["query"])
        keyword_counts.update(tokens)

        processed_ticket = ticket.copy()
        processed_ticket["tokens"] = tokens
        processed_tickets.append(processed_ticket)

    top_keywords = keyword_counts.most_common(5)

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with OUTPUT_FILE.open("w", encoding="utf-8") as file:
        json.dump(processed_tickets, file, indent=4, ensure_ascii=False)

    print("\n========== CATEGORY STATISTICS ==========")
    for category, count in sorted(category_counts.items()):
        print(f"{category}: {count}")

    print("\n========== TOP 5 KEYWORDS ==========")
    for word, count in top_keywords:
        print(f"{word}: {count}")

    print(f"\nCleaned tickets saved successfully: {OUTPUT_FILE}")

    return processed_tickets


def main():
    """Load the dataset, clean it, analyse it and save the output."""
    try:
        with INPUT_FILE.open("r", encoding="utf-8") as file:
            tickets = json.load(file)
    except FileNotFoundError:
        print(f"Error: {INPUT_FILE} not found.")
        return
    except json.JSONDecodeError:
        print(f"Error: invalid JSON in {INPUT_FILE}.")
        return

    if not isinstance(tickets, list):
        print(f"Error: {INPUT_FILE} must contain a JSON list of tickets.")
        return

    print("========== TICKET PROCESSING ==========")
    print(f"Original tickets: {len(tickets)}")

    cleaned_tickets = clean_tickets(tickets)
    print(f"Valid tickets after cleaning: {len(cleaned_tickets)}")

    analyze_tickets(cleaned_tickets)


if __name__ == "__main__":
    main()
