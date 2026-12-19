# Execution Plan: Module 2

## Files to change

### 1. `build_index.py` — Add `split_into_rules()`
Fill the `split_into_rules(text)` function to parse the cleaned handbook into individual rule passages. Use `RULE_ID_PATTERN.finditer()` to find all rule headings. For each match, extract `rule_id` (group 1) and `title` (group 2). Slice the text from the end of the current heading to the start of the next heading (or end of handbook) for the rule's `text`. Construct `full_content` as `f"{rule_id} {title}\n\n{text}"`. Return a list of dicts with these four fields, in handbook order.

### 2. `handbook_search.py` — Add `search()`
Fill the `search(question)` function to retrieve the most relevant passages. Call `open_collection()` first to fail fast if the index is missing. Then call `embed_question(question)` to get the question vector. Use `collection.query(query_embeddings=[vector], n_results=TOP_K)` to get results. For each result, build a passage dict from its metadata (`rule_id`, `title`, `text`, `source`) and calculate `score = max(0.0, min(1.0, 1 - distance))`. Return the list of passages in Chroma's order (best first).

### 3. `handbook_search.py` — Add `found_rule_ids()`
Fill the `found_rule_ids(reply, passages)` function to filter the reply's citations. Use `RULE_ID.findall(reply)` to extract all IDs mentioned in the reply. Create a set of valid IDs from passages (`{p["rule_id"] for p in passages}`). Keep only IDs that appear in both, preserving the order they first appear in the reply (use a dict or list with membership check to avoid duplicates). Return the filtered list of IDs.

### 4. `tests/test_missing_index.py` — New test file
Create a focused test that verifies `search()` propagates `FileNotFoundError` when the index is missing, and that no embedding call is made (by using a mock that fails if called). This directly tests the fail-fast contract that FR2 describes.

## Tests to run

1. `pytest tests/test_module2.py` — All existing tests pass (live test skipped)
2. `pytest tests/test_missing_index.py` — New test for missing index propagation
3. `build_index.py` — Ends with "Rules indexed: 12"
4. `ask.py "What is my meal limit?" --as E012` — Cites FIN-001 correctly
5. `ask.py "What does rule FIN-099 say?" --as E012` — No citation for FIN-099
6. `check.py` — All checks pass

## What will not be done

- No changes to the given helpers: `open_collection()`, `embed_question()`, download, embedding, storing
- No changes to `handler.py`, `main.py`, or the UI
- No changes to the locked test file `tests/test_module2.py`
- No optimization of TOP_K or embedding parameters (use as given)
- No additional features beyond the three functions and the missing-index test
