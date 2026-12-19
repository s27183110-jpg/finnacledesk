# Requirements - Module 1: The Gemini Call

## Goal
Implement `call_gemini(message_text, system_instruction)` to send user questions to Google's Gemini API and return the answer with accurate token counts. This function is the bridge between FinnacleDesk and the AI model that answers employee questions.

## Functional Requirements

### FR1: Send message to Gemini and return the reply
The function must call Gemini using the Google GenAI library with:
- The model name from the `MODEL_NAME` constant (`gemini-3.5-flash-lite`)
- The user's message text as the content
- The system instruction that defines FinnacleDesk's behavior

**Test:** `test_it_returns_the_answer()` and `test_it_sends_the_question_and_the_instruction()` verify that the function sends the correct parameters and returns Gemini's reply text. The live test (`test_live_gemini_answers()`) confirms it works with the real API.

### FR2: Return real token counts from Gemini
The function must read three token counts from the response's `usage_metadata` field:
- `prompt_token_count` → returned as `input_tokens`
- `candidates_token_count` → returned as `output_tokens`  
- `total_token_count` → returned as `total_tokens`

These numbers determine what LangSmith reports for cost tracking, so they must come from Gemini's response, never estimated or invented.

**Test:** `test_it_returns_the_real_token_counts()` verifies that all three token counts are read from the response's `usage_metadata` and returned in the correct dictionary format.

### FR3: Retry failed calls up to 3 times
When a Gemini call fails due to network issues (connection errors, timeouts, overload), the function must retry automatically. The retry policy:
- Maximum 3 attempts total (not 3 retries after the first try)
- Exponential backoff: wait 1 second before the 2nd attempt, 2 seconds before the 3rd attempt
- After 3 failures, raise `GeminiAPIError` with the message "Gemini API unavailable after 3 attempts"

The retry applies only to network-related exceptions. Other errors (like invalid API key) fail immediately without retry.

**Test:** `test_a_failure_is_retried()` confirms that one failure triggers a second attempt. `test_it_gives_up_after_three_attempts()` verifies that after 3 failures, the function raises `GeminiAPIError` and stops trying.

### FR4: Measure total duration including retries
The function must return a `duration` field (in seconds) that measures the entire operation from start to finish, including all retry attempts and wait times.

**Test:** `test_it_reports_how_long_the_call_took()` checks that the duration is a number >= 0.

### FR5: Handle empty responses gracefully
If Gemini returns a response but the text is empty or None, return an empty string `""` for the reply field rather than raising an error.

**Test:** This is validated implicitly through the test suite, which checks that the reply field always exists in the returned dictionary.

## Guardrails

### G1: API key security
The API key must be read from the environment variable `GEMINI_API_KEY` only. The key must never be printed to logs, written to files, or exposed in error messages.

**Enforcement:** The code uses `os.getenv("GEMINI_API_KEY")` to read the key. No logging or printing statements will reference the key. The final Finish check searches staged files for key patterns to ensure none leaked.

### G2: Preserve LangSmith tracing
The existing `@traceable` decorator above `call_gemini()` must remain unchanged so that LangSmith can record each call's tokens and cost.

**Enforcement:** The implementation will not modify or remove the `@traceable` line. The code generation plan will explicitly note to keep it as-is.

### G3: Never invent token counts
If the response's `usage_metadata` is missing or incomplete, the code must fail with an error rather than returning estimated or zero values. Cost tracking depends on accurate numbers.

**Enforcement:** The code will directly access `usage_metadata.prompt_token_count`, `usage_metadata.candidates_token_count`, and `usage_metadata.total_token_count` without fallback values. If these fields are missing, Python will raise an `AttributeError`, which is the correct behavior.

## Success Criteria

The module is complete when:
1. All tests in `tests/test_module1.py` pass (except the live test, which is skipped)
2. `uv run ask.py "What is FinnacleDesk?" --as E012` prints a reply with token counts > 0
3. `uv run check.py` passes all 7 checks
4. No API keys appear in staged files
