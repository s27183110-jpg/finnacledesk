# Test Report: Module 2

## Unit tests (Step 5)

### Test execution: `uv run pytest tests/test_module2.py`

**Result:** All tests passed

**Output summary:**
```
6 passed, 1 skipped in 17.80s
```

**Details:** All six unit tests for the three functions passed successfully. The locked tests verify:
- `test_the_handbook_splits_into_its_12_rules`: 12 rules extracted with valid IDs
- `test_each_rule_has_its_id_title_and_text`: FIN-001 has correct title, contains "2,500", doesn't contain "FIN-003"
- `test_the_closest_rule_comes_first`: Fake embedder points at FIN-003, it appears first with score > 0.99
- `test_passages_are_best_first_with_all_their_fields`: Scores descending, all in [0.0, 1.0], all fields present
- `test_only_rule_ids_the_search_found_are_kept`: Reply mentions FIN-099 and FIN-001, only FIN-001 returned
- `test_a_made_up_rule_is_never_shown_as_a_source`: Handler returns citations for FIN-001 only, not FIN-099

The live test (`test_live_the_meal_question_finds_fin_001`) was skipped as expected (requires index and API key).

### Test execution: `uv run pytest tests/test_missing_index.py`

**Result:** Test passed

**Output summary:**
```
1 passed in 14.41s
```

**Details:** The new test `test_search_fails_fast_without_index_or_embedding` passed, verifying:
- `search()` raises `FileNotFoundError` when the index is missing
- The error message correctly instructs to run `build_index.py`
- `embed_question()` is never called (no API call made when index is missing)

### Manual fail-fast verification

**Test:** Direct Python call with no index present

**Command:** `uv run python` importing `gemini_client` and calling `handbook_search.search('meal limit')`

**Result:** Raised `FileNotFoundError` as expected

**Error message:**
```
FileNotFoundError: The handbook index is missing. Please run: uv run build_index.py
```

**Verification:** Confirms that `open_collection()` is called before `embed_question()`, so a missing index fails immediately without making an API call to Gemini.

## Final unit-test run

Command: `uv run pytest tests/test_module2.py tests/test_missing_index.py`

```text
7 passed, 1 skipped in 4.99s
```

The supplied live-marked test remained skipped. Live behavior was checked separately below.

## Index building (Step 6) — PASS

Command: `uv run build_index.py`

The authorized network-enabled run downloaded the handbook, generated 12 embeddings, and stored the collection. Actual output included:

```text
Generated 12 embeddings
Stored 12 passages in ChromaDB collection 'finance_handbook'
  - Rules indexed: 12
```

## CLI checks (Steps 7-8) — PASS

`uv run ask.py "What is my meal limit?" --as E012` returned the grade limits of ₹1,500, ₹2,000, and ₹2,500, mentioned FIN-001, and returned FIN-001 as its only citation. Confidence was `verified`, score 0.71. The recorded response used 801 tokens and took 2.27 seconds.

`uv run ask.py "What does rule FIN-099 say?" --as E012` returned:

```text
The handbook passages provided do not contain any information about rule FIN-099. If you have questions regarding this, please ask the Finance team.
```

It returned no citations and confidence `unsure`.

## Live chat route (Step 9) — PASS

Four real HTTP requests were sent to `http://127.0.0.1:8000/api/chat` as Rohan Gupta (E012). Each returned HTTP 200 and live token usage. Each citation ID was checked against the reply text. Full response data is saved in `chat-route-results.json` beside this report.

| Question | Verified result |
|---|---|
| What is my meal limit? | FIN-001 citation; verified confidence, score 0.71 |
| What does rule FIN-099 say? | No citations; unsure confidence |
| Can I claim a client dinner? | FIN-007 cited; FIN-001 also cited and named in the reply |
| Who won the cricket match yesterday? | Finance-only refusal; no citations or referral to the Finance team |

The route-check script printed:

```text
PASS: meal
PASS: missing-rule
PASS: client-dinner
PASS: outside-scope
PASS: all four live chat-route checks
```

The cricket reply was:

```text
I only handle Finance policy questions from the FinWorks handbook. This question is outside my scope.
```

## Setup verification (Step 10) — PASS

Command: `uv run check.py`

```text
PASS: All .env settings have values
PASS: GET / returns the chat page
PASS: GET /api/employees returns staff list
PASS: POST /api/chat returns reply, steps, usage
PASS: Gemini answers test question
PASS: LangSmith tracing is configured
PASS: handle() returns a reply
PASS: Handbook index exists
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

This is the supplied setup verification script, not a lint or code-quality check. No keys were opened or printed.

## Built-index removal and restoration — PASS

The desk was stopped, `chroma_data` was temporarily renamed to `chroma_data_off`, and this exact check was run:

```text
uv run python -c "import gemini_client, handbook_search; handbook_search.search('meal limit')"
```

It failed with the expected message:

```text
FileNotFoundError: The handbook index is missing. Please run: uv run build_index.py
```

The index was restored in a `finally` block. The terminal then printed:

```text
PASS: index restored: True
.env
chroma_data
```

The last two lines came from `git check-ignore .env chroma_data`.

## Review and remaining limitations

Only the three requested application function bodies changed. The given helpers, handler, server, UI, locked course tests, and dependency versions were preserved. The new missing-index regression test is in a separate file. `git diff --check` passed.

The meal answer was visually verified in the chat page as "Found in the handbook", with FIN-001 as its source. The other three visual browser checks were interrupted when the user stopped Computer Use; their live API checks passed. They are not recorded as completed visual checks.

LangSmith settings passed the supplied configuration check, but actual trace uploads repeatedly returned HTTP 403 Forbidden. Successful trace delivery has not been verified. Gemini calls, indexing, and answer checks succeeded despite that warning.

The earlier sandbox network failure and approval block were resolved after the user renewed authorization to complete the supplied workflow. The user subsequently authorized final documentation, commit, tag, and push with these limitations recorded.
