# Execution Plan - Module 1

## Files to Change

### 1. `gemini_client.py` (modify)
Fill in the body of `call_gemini(message_text, system_instruction)`. The function signature, imports, `MODEL_NAME`, `GeminiAPIError`, and the `@traceable` decorator are already in place and will not be changed.

**What I'll add:**
- An internal helper function `_make_api_call()` that creates the Gemini client and calls `generate_content()`
- A `@retry` decorator on `_make_api_call()` with tenacity's `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`
- Logic in `call_gemini()` to:
  - Start a timer before the first attempt
  - Call `_make_api_call()` (which handles retries automatically)
  - Stop the timer after success or after all retries fail
  - Extract the reply text (or "" if empty/None)
  - Extract token counts from `usage_metadata` (prompt_token_count, candidates_token_count, total_token_count)
  - Return the dict with `reply`, `usage_metadata`, and `duration`
  - If all retries fail, raise `GeminiAPIError("Gemini API unavailable after 3 attempts")`

**Lines of code:** Approximately 25-30 lines (the helper function, the main logic, and error handling)

## Tests to Write

No new test files. The existing `tests/test_module1.py` is locked and contains all the tests needed:
- `test_it_returns_the_answer()` - verifies the reply text is returned
- `test_it_returns_the_real_token_counts()` - checks token counts are read from usage_metadata
- `test_it_sends_the_question_and_the_instruction()` - confirms correct parameters sent to Gemini
- `test_it_reports_how_long_the_call_took()` - validates duration is measured
- `test_a_failure_is_retried()` - ensures failures trigger retry
- `test_it_gives_up_after_three_attempts()` - confirms max 3 attempts before raising error
- `test_live_gemini_answers()` - calls real Gemini (skipped unless RUN_LIVE=1)

## Verification Steps

After writing the code, I will run:

1. **Unit tests:** `uv run pytest tests/test_module1.py` - all tests must pass (live test skipped)
2. **CLI test:** `uv run ask.py "What is FinnacleDesk?" --as E012` - must return reply with token counts > 0
3. **Full check:** `uv run check.py` - all 7 checks must pass
4. **Chat endpoint test:** Send a POST to `127.0.0.1:8000/api/chat` to verify the full integration works

## What I Will Not Do

- **Not changing** any other files: `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/*`, or the locked test file `tests/test_module1.py` remain exactly as they are
- **Not adding** new dependencies to `pyproject.toml` - all required libraries (google-genai, tenacity, langsmith) are already listed
- **Not creating** additional test files unless a test failure reveals a gap (though the existing tests should be comprehensive)
- **Not modifying** the `@traceable` decorator or any imports/constants at the top of `gemini_client.py`
- **Not implementing** conversation history handling (that's Module 3)
- **Not adding** image support (that's Module 2)
- **Not creating** custom exception types beyond the given `GeminiAPIError`

## Summary

This is a one-file, one-function change. I'll implement the core Gemini API call with automatic retry logic, accurate token counting, and timing measurement. The existing test suite will verify everything works correctly.
