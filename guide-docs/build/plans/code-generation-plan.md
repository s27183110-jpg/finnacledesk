# Code Generation Plan - Module 1

## File: `gemini_client.py`

### Step 1: Create the internal API call helper function
- [x] Define `_make_api_call(message_text, system_instruction)` inside `call_gemini()`
- [x] Create Gemini client using `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Call `client.models.generate_content()` with:
  - `model=MODEL_NAME`
  - `contents=message_text`
  - `config=types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Return the response object

**Why an internal function:** This isolates the API call so the retry decorator can wrap just the network operation, while `call_gemini()` handles timing and result formatting.

### Step 2: Add retry decorator to the helper function
- [x] Apply `@retry` decorator to `_make_api_call()` with:
  - `stop=stop_after_attempt(3)` - maximum 3 attempts total
  - `wait=wait_exponential(multiplier=1, min=1, max=4)` - wait 1s, then 2s, then 4s
  - `reraise=True` - let the final exception bubble up after 3 failures

**Why these settings:** The module prompt specifies exactly these tenacity parameters. Exponential backoff gives Gemini time to recover if it's overloaded.

### Step 3: Implement the main call_gemini() logic
- [x] Start timing with `start_time = time.time()`
- [x] Wrap `_make_api_call()` in a try-except block
- [x] In the try block:
  - Call `response = _make_api_call(message_text, system_instruction)`
  - Extract reply text: `reply = response.text if response.text else ""`
  - Extract token counts from `response.usage_metadata`:
    - `input_tokens = response.usage_metadata.prompt_token_count`
    - `output_tokens = response.usage_metadata.candidates_token_count`
    - `total_tokens = response.usage_metadata.total_token_count`
  - Calculate duration: `duration = time.time() - start_time`
  - Return the dict: `{"reply": reply, "usage_metadata": {...}, "duration": duration}`

**Why direct attribute access:** We want the code to fail loudly if token counts are missing, rather than silently returning wrong values. This enforces guardrail G3.

### Step 4: Add error handling
- [x] In the except block, catch all exceptions after retries exhaust
- [x] Calculate final duration: `duration = time.time() - start_time`
- [x] Log the error at ERROR level (without exposing the API key)
- [x] Raise `GeminiAPIError("Gemini API unavailable after 3 attempts")`

**Why log before raising:** This helps debugging in production while still giving `handler.py` a clean exception to convert into a user-friendly message.

## Verification After Code Generation

After implementing these steps, I will:

1. Run `uv run pytest tests/test_module1.py` and verify all tests pass (live test skipped)
2. Run `uv run ask.py "What is FinnacleDesk?" --as E012` and confirm it returns a reply with real token counts
3. Run `uv run check.py` and verify all 7 checks pass
4. Test the POST /api/chat endpoint using FastAPI's TestClient

## Notes

- The `@traceable` decorator stays exactly as it is above `call_gemini()` - I will not modify it
- All imports and constants at the top of the file remain unchanged
- The `call_gemini()` function signature and docstring remain unchanged
- Only the body (currently `raise NotImplementedError(...)`) gets replaced
