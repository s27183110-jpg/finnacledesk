# Requirements: Module 2 — RAG over the handbook

## Goal

Enable FinnacleDesk to answer Finance questions from the company's handbook instead of from Gemini's training data. Retrieve relevant handbook rules, give them to Gemini as context, and show as sources only rules that were actually retrieved. This ensures the finance team can verify every answer and prevents fabricated rule IDs from appearing as citations.

## Functional requirements

**FR1: Split handbook into passages.** Use the given `RULE_ID_PATTERN` to find rule headings (e.g., `### **FIN-001 Meals**`). Each rule's text runs from the end of its heading to the start of the next heading, so rule boundaries are preserved and no rule swallows another. Return a list of dicts with `rule_id`, `title`, `text`, and `full_content` (the text that gets embedded). *Test: 12 rules; FIN-001 contains "2,500" but not "FIN-003".*

**FR2: Search by semantic similarity.** Call `open_collection()` first (before `embed_question()`), so a missing index fails immediately with a clear `FileNotFoundError`, avoiding an unnecessary API call. Then embed the question and query the collection for the TOP_K closest passages. Calculate each score as `1 - cosine_distance`, clamped to [0.0, 1.0]. Return passages best first, each with `rule_id`, `title`, `text`, `source`, and `score`. *Test: Fake embedder points at FIN-003; it appears first with score > 0.99; all scores descending in [0.0, 1.0].*

**FR3: Filter citations to found rule IDs.** Use the given `RULE_ID` regex to find all IDs mentioned in the reply, then keep only IDs that exist in the search's passages, in the order the reply first names them. Each ID appears once. This is deterministic plain Python with exact case-sensitive matching, no AI call. *Test: Reply mentions "FIN-099 and FIN-001"; given passages [FIN-001, FIN-003], return ["FIN-001"] only.*

## Guardrails

**No fabricated sources:** A made-up rule ID such as FIN-099 never appears in citations, even if Gemini mentions it. `found_rule_ids()` enforces this by checking membership in the actual passages. *Test: `test_a_made_up_rule_is_never_shown_as_a_source`.*

**Missing index propagates error:** If the index doesn't exist, `open_collection()` raises `FileNotFoundError` with instructions to run `build_index.py`. The search must not catch this. *Test: Direct call to `search()` without an index raises `FileNotFoundError`.*

**Respect the given interface:** Only `split_into_rules()`, `search()`, and `found_rule_ids()` change. The download, embedding, storing, and locked tests remain unchanged.

## How tested

All requirements verified by `pytest tests/test_module2.py`, integration tests with `build_index.py` (outputs "Rules indexed: 12"), `ask.py` queries (FIN-001 cited for meal questions, FIN-099 never shown as a source), and `check.py` (all checks pass).
