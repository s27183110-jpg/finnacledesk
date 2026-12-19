# Requirement Verification Questions - Module 1

## Question 1: Retry decorator placement
When a Gemini call fails, should the retry logic be applied using tenacity's `@retry` decorator on the whole `call_gemini()` function, or should it wrap only the internal API call?

**Options:**
- A) Use `@retry` decorator on the whole `call_gemini()` function (simpler, retries everything including timing)
- B) Use `@retry` on a separate internal function that only does the API call (isolates retry logic) **[RECOMMENDED]**
- C) Manually implement retry with a loop (more control but more code)
- D) Other (please describe)

**Why B is recommended:** The docstring says the duration should include retries, which suggests measuring around all attempts. Option B keeps the retry logic clean while letting us time the entire operation.

[Answer]:
B
---

## Question 2: Empty response handling
If Gemini returns a response object but `response.text` is empty or None, should we:

**Options:**
- A) Return an empty string "" for the reply field (matches the docstring: "reply: the answer's text ("" if there is none)")  **[RECOMMENDED]**
- B) Raise GeminiAPIError because an empty response might indicate a problem
- C) Retry the call, treating empty response as a failure
- D) Other (please describe)

**Why A is recommended:** The docstring explicitly says to return "" if there is no text, suggesting this is an expected case to handle gracefully.

[Answer]:
A
---

## Question 3: Which exceptions should trigger a retry?
When calling Gemini, which types of errors should we retry?

**Options:**
- A) Only network-related exceptions (connection errors, timeouts) **[RECOMMENDED]**
- B) All exceptions except KeyboardInterrupt
- C) Only specific Google API exceptions (if they provide them)
- D) Other (please describe)

**Why A is recommended:** Network issues are transient and worth retrying. Other errors (like invalid API key or malformed requests) won't be fixed by retrying.

[Answer]:
A
---

## Question 4: Final error message in GeminiAPIError
When all 3 retry attempts fail, what message should GeminiAPIError contain?

**Options:**
- A) A generic message like "Gemini API unavailable after 3 attempts" **[RECOMMENDED]**
- B) The original exception message from the last failed attempt
- C) A detailed message listing all 3 attempts and their errors
- D) Other (please describe)

**Why A is recommended:** The module prompt says "raise GeminiAPIError with a short message", and handler.py will convert it to a user-friendly message anyway, so a simple generic message is enough.

[Answer]:
A
---

## Assumptions

Based on the existing code and module prompt, I'm making these assumptions:

1. **API key validation**: We won't validate the API key format before calling Gemini. If the key is missing or invalid, the first API call will fail and we'll handle it like any other error.

2. **Timing measurement**: The duration field should include all retry attempts, not just the successful call. I'll start the timer before the first attempt and stop it after getting a response or exhausting retries.

3. **Token count reliability**: The response's `usage_metadata` will always have `prompt_token_count`, `candidates_token_count`, and `total_token_count` fields when the call succeeds. If any are missing, that's unexpected and we should let it raise an error rather than making up values.

4. **System instruction format**: The `system_instruction` parameter comes as a plain string and gets passed directly to `GenerateContentConfig(system_instruction=...)` without further processing.

5. **Model name**: We use the given `MODEL_NAME = "gemini-3.5-flash-lite"` constant exactly as specified, without validating whether that model exists.

6. **Response structure**: When the call succeeds, `response.text` contains the reply text. We access it directly without checking for alternative fields like `response.candidates[0].content.parts[0].text`.

Please review these assumptions. If any seem wrong or need clarification, let me know.
