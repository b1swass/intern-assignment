# AI Intern Take-Home Assignment

Solutions for the AI Intern pre-hiring assignment:

- Part 1 — Python data cleaning and basic NLP (`task1_nlp_cleaner.py`)
- Part 2 — Public API integration with logging and offline fallback
  (`task2_api_client.py`)
- Part 3 — Prompt engineering, RAG and AI safety answers (`ANSWERS.md`)

Repository: <https://github.com/b1swass/intern-assignment>

## Project structure

```text
.
├── data/
│   ├── support_tickets.json      # raw input tickets
│   └── cleaned_tickets.json      # generated output from Part 1
├── task1_nlp_cleaner.py
├── task2_api_client.py
├── ANSWERS.md                    # written answers for Part 3
├── README.md
├── requirements.txt
├── pyproject.toml
└── uv.lock
```

## Requirements

- Python 3.13+ (matches `pyproject.toml`)
- `requests` (only third-party dependency)

## Setup

1. Clone the repository and enter the project directory:

   ```bash
   git clone https://github.com/b1swass/intern-assignment.git
   cd intern-assignment
   ```

2. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   source .venv/bin/activate        # Linux/macOS
   # .venv\Scripts\activate         # Windows
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

## Run Part 1 — Data cleaning & NLP

```bash
python task1_nlp_cleaner.py
```

The script reads `data/support_tickets.json`, then:

1. Removes duplicate `ticket_id` values (keeps the first occurrence).
2. Drops tickets with a `None`, empty, or whitespace-only query.
3. Removes HTML tags such as `<br>` and normalises whitespace.
4. Lowercases, removes punctuation, tokenizes, removes stop words, and applies
   light rule-based stemming.
5. Prints category counts and the top 5 keywords.
6. Writes the tokenized records to `data/cleaned_tickets.json`.

Expected output:

```text
========== TICKET PROCESSING ==========
Original tickets: 9
Valid tickets after cleaning: 6

========== CATEGORY STATISTICS ==========
Finance: 1
HR: 2
IT: 3

========== TOP 5 KEYWORDS ==========
vpn: 2
day: 2
reset: 1
password: 1
urgent: 1
```

## Run Part 2 — API client

```bash
python task2_api_client.py
```

This calls `https://jsonplaceholder.typicode.com/posts` with a 10-second
timeout, takes the first 5 posts, and prints clean document dictionaries with
`doc_id`, `title`, `content`, and `word_count`. Request start, success, and
failure are logged with timestamps.

### Test the error handling / fallback path

Point the client at a non-existent endpoint (or disconnect from the network):

```bash
python task2_api_client.py --url https://jsonplaceholder.typicode.com/invalid-endpoint
```

The HTTP error is logged, a warning is emitted, and two local mock documents are
used so the program exits normally instead of crashing. A custom timeout can be
set with `--timeout` (for example `--timeout 2`).

## Part 3 — Written answers

See [`ANSWERS.md`](ANSWERS.md) for the HR FAQ system prompt, temperature/top_p
explanation, chunking and overlap discussion, and prompt-injection guardrails.

## Assumptions and decisions

- Stop-word list: The assignment specifies a small predefined list, so I used
  that list rather than downloading a full corpus. This keeps the project
  dependency-free and the behaviour predictable.
- Stemming: I implemented the optional +2 bonus with conservative suffix
  rules instead of adding `nltk`/`spacy`. It correctly normalises examples such
  as `days → day`, `windows → window`, and `flickering → flicker`, but it is not
  a full linguistic stemmer (e.g. `updated → updat`).
- Duplicate order: Deduplication happens before invalid-ticket filtering, as
  stated in the assignment: the _first_ occurrence of a `ticket_id` is kept,
  even if that occurrence is later discarded for having no query.
- Paths: Data paths are resolved relative to the script using `pathlib`, so
  the scripts work whether they are run from the project root or elsewhere.
- Fallback data: The two mock posts are deliberately local and shaped like
  the API response, so the same `transform_posts()` function handles both live
  and fallback data.
- API content: JSONPlaceholder returns placeholder/Latin text; this is
  expected and is not an error in the transformation.

## Challenges encountered

- The sample data mixes duplicates, `null`, whitespace-only strings, HTML tags,
  and punctuation. Cleaning order matters: duplicate removal has to happen
  before validity filtering to match the required "keep first occurrence" rule.
- A very short timeout (`0.00001`) in the initial draft made every request fail.
  The final version uses a realistic 10-second timeout and a separate `--url`
  option for intentionally testing failures.
- Choosing a stemming strategy was a trade-off between accuracy and avoiding a
  heavy NLP dependency; simple suffix rules are transparent and sufficient for
  this dataset.

## Git hygiene

- `.venv/`, `__pycache__/`, `.env`, and editor folders are ignored via
  `.gitignore`, so no virtual environment or secrets are committed.
