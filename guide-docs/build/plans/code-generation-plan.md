# Code Generation Plan: Module 2

## Steps

- [x] **Step 1:** Fill `split_into_rules(text)` in `build_index.py`
  - Use `RULE_ID_PATTERN.finditer(text)` to find all rule heading matches
  - For each match, extract `rule_id = match.group(1)` and `title = match.group(2)`
  - Calculate `start = match.end()` (end of heading line)
  - Calculate `end` as the start of the next match, or `len(text)` for the last rule
  - Extract `rule_text = text[start:end].strip()`
  - Build `full_content = f"{rule_id} {title}\n\n{rule_text}"`
  - Append `{"rule_id": rule_id, "title": title, "text": rule_text, "full_content": full_content}` to results list
  - Return the list of rule dicts

- [x] **Step 2:** Fill `search(question)` in `handbook_search.py`
  - Call `collection = open_collection()` first (before embedding, to fail fast)
  - Call `vector = embed_question(question)` to get the question embedding
  - Call `results = collection.query(query_embeddings=[vector], n_results=TOP_K)`
  - Extract `distances = results["distances"][0]` and `metadatas = results["metadatas"][0]`
  - For each index i, build passage dict:
    - Copy all fields from `metadatas[i]` (rule_id, title, text, source)
    - Calculate `score = max(0.0, min(1.0, 1 - distances[i]))`
    - Add score to passage dict
  - Return list of passage dicts

- [x] **Step 3:** Fill `found_rule_ids(reply, passages)` in `handbook_search.py`
  - Use `RULE_ID.findall(reply)` to extract all IDs mentioned in the reply
  - Build set of valid IDs: `valid_ids = {p["rule_id"] for p in passages}`
  - Create empty list `found` and empty set `seen` for deduplication
  - For each ID in the findall results:
    - If ID in valid_ids and ID not in seen:
      - Append ID to found list
      - Add ID to seen set
  - Return found list

- [x] **Step 4:** Create `tests/test_missing_index.py`
  - Import pytest, handbook_search, and unittest.mock
  - Write test function `test_search_fails_fast_without_index_or_embedding`
  - Use `monkeypatch.setattr(handbook_search, "open_collection", lambda: (_ for _ in ()).throw(FileNotFoundError("The handbook index is missing. Please run: uv run build_index.py")))`
  - Use `monkeypatch.setattr(handbook_search, "embed_question", Mock(side_effect=Exception("Should not be called")))`
  - Verify that `handbook_search.search("test question")` raises FileNotFoundError
  - Verify that the embed_question mock was never called (using `assert_not_called()`)

- [x] **Step 5:** Run `pytest tests/test_module2.py` and `pytest tests/test_missing_index.py`
  - Student executed: `uv run pytest tests/test_module2.py` → 6 passed, 1 skipped in 17.80s
  - Student executed: `uv run pytest tests/test_missing_index.py` → 1 passed in 14.41s
  - Direct verification: `handbook_search.search('meal limit')` with no index raised FileNotFoundError as expected

- [x] **Step 6:** Run `build_index.py` to build the full index
  - Executed `uv run build_index.py`: "Rules indexed: 12"

- [x] **Step 7:** Test meal limit question via CLI
  - Executed `uv run ask.py "What is my meal limit?" --as E012`
  - FIN-001 was the sole citation and was named in the reply; confidence was verified at 0.71

- [x] **Step 8:** Test fabricated rule question via CLI
  - Executed `uv run ask.py "What does rule FIN-099 say?" --as E012`
  - The reply explained the missing rule and returned no citations

- [x] **Step 9:** Test POST /api/chat route with real server
  - Four live requests to `http://127.0.0.1:8000/api/chat` passed: meal, missing rule, client dinner, and cricket
  - Verified citations, confidence, live usage, and the Finance-only refusal; full evidence is in `guide-docs/build/chat-route-results.json`
  - The meal answer was visually verified; the remaining browser display checks were stopped by the user

- [x] **Step 10:** Run `check.py` for setup verification
  - Executed `uv run check.py`: "Results: 8/8 checks passed"
  - Actual LangSmith trace uploads returned HTTP 403 despite the passing configuration check; recorded in the test report
