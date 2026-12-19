# Requirements Verification Questions: Module 2

## Question 1: Handling malformed headings
The handbook has 12 rules with the pattern `### **FIN-001 Title**`. If a heading is malformed (missing asterisks, wrong format), should `split_into_rules()`:

A. Skip the malformed heading and continue with the next valid rule

B. Raise an error and stop processing

C. Try to parse it anyway with a more lenient pattern

D. Other (please describe)

**Recommended:** A — Skip malformed headings. The given RULE_ID_PATTERN is strict, so a malformed heading won't match and won't become a rule. The handbook text between rules will be part of the previous rule's text, which is acceptable since we control the handbook format.

[Answer]: A. Skip sections without a valid rule ID. Use the given RULE_ID_PATTERN. Each valid rule's text runs from the end of its matched heading to the start of the next matched rule heading, or to the end of the handbook, so it never includes the next rule heading.

---

## Question 2: Empty rule text
If a rule heading appears at the very end of the handbook with no text after it, should its text field be:

A. An empty string ""

B. Skip that rule entirely (don't include it in the results)

C. Use just the heading as the text

D. Other (please describe)

**Recommended:** A — Include it with an empty string. The rule exists in the handbook, so we should represent it. The full_content will still have the rule_id and title, so embedding will capture something.

[Answer]: A. Include the rule with an empty text string. Its full_content still begins with its rule_id and title.

---

## Question 3: Score clamping
When calculating score as `1 - cosine_distance`, if the distance is somehow negative or greater than 2 (which shouldn't happen with cosine distance, but just in case):

A. Clamp the score strictly between 0.0 and 1.0

B. Trust Chroma's output and don't clamp

C. Raise an error if the value is unexpected

D. Other (please describe)

**Recommended:** A — Clamp to [0.0, 1.0] using `max(0.0, min(1.0, score))`. This is defensive programming and handles any edge cases in Chroma's distance calculations.

[Answer]: A. The score is 1 minus the cosine distance returned by Chroma, clamped to [0.0, 1.0]. Return passages best first in Chroma's order. Return an empty list only when the search finds nothing. If the index has not been built, the given open_collection() raises the clear error asking to run build_index.py; search() must not catch or hide that error.

---

## Question 4: Rule ID extraction in found_rule_ids()
When searching for rule IDs in the reply text, should we:

A. Use the RULE_ID pattern (capital letters, hyphen, three digits) and match word boundaries only

B. Search for any occurrence of the pattern anywhere in the text

C. Parse the reply more strictly (only after certain phrases like "Per" or "See")

D. Other (please describe)

**Recommended:** A — Use the RULE_ID regex with word boundaries (`\b[A-Z]+-\d{3}\b`). This catches all mentions naturally without being too strict about context.

[Answer]: A. Use the given RULE_ID pattern exactly, with its word boundaries and case sensitivity. Keep a matched ID only if it occurs in the search's passages. This is plain Python with no AI call, so a made-up ID such as FIN-099 never becomes a source.

---

## Question 5: Order of found rule IDs
When multiple occurrences of the same rule ID appear in the reply, should we:

A. Return it only once, based on its first occurrence

B. Return it multiple times if mentioned multiple times

C. Return it once per unique ID, sorted alphabetically

D. Other (please describe)

**Recommended:** A — Return each unique ID once, in the order it first appears. This matches the prompt requirement "in the order the reply first names them" and avoids duplicates in the citations list.

[Answer]: A. Return each ID once, in the order the reply first names it, and only if the search returned it. Use plain Python, with no AI call.

---

## Question 6: Case sensitivity in rule ID matching
Should rule ID matching be:

A. Case-sensitive (FIN-001 matches, but fin-001 doesn't)

B. Case-insensitive (fin-001 would also match)

C. Mixed (normalize to uppercase before comparing)

D. Other (please describe)

**Recommended:** A — Case-sensitive. The handbook uses uppercase (FIN-001, AUTO-001), and the RULE_ID pattern already specifies `[A-Z]+`. Gemini will cite them correctly, so we don't need to handle lowercase variants.

[Answer]: A. Case-sensitive exact matching using the given RULE_ID pattern. Do not normalize lowercase variants. Gemini may invent IDs, so the code must enforce membership in the actual retrieved passages rather than trust the model.

---

## Assumptions

1. **Handbook format is controlled:** The handbook follows the strict format with `### **RULE-ID Title**` headings. We won't encounter arbitrary markdown variations.

2. **Chroma distance is reliable:** The cosine distance from Chroma will be in the expected range [0, 2], where 0 means identical and 1 means orthogonal.

3. **TOP_K is sufficient:** Retrieving 5 passages (TOP_K=5) will give Gemini enough context without overwhelming it.

4. **Rule IDs are unique:** Each rule ID appears only once in the handbook as a heading, though it may be referenced in other rules' text.

5. **Gemini cites consistently:** When Gemini references a rule, it uses the exact ID format from the handbook (e.g., FIN-001), not variations.

6. **No partial overlaps:** Rule headings don't overlap. Each heading marks the start of a new rule, and there are no nested sections within a rule that could be confused as separate rules.

Please review these questions and assumptions. Fill in your answer after each `[Answer]:` line, or confirm if the recommended options work for you.
