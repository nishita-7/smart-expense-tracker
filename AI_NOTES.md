# AI Notes

## Which parts were AI-generated vs. written by me

- **Written by me first:** I initially built the basic project framework myself — setting up the project structure, deciding how the API should be organized & implementing a simple working version of the core functionality.
- **AI-generated (Claude):** After that, I used Claude to restructure & improve the implementation of `src/main.py`, `src/models.py`, `src/storage.py` & the base structure of `tests/test_api.py`. Rather than copying it directly, I went through the generated code block by block with explanations before integrating it into my project, using it as a way to improve code quality & organization.
- **Written/decided by me:**
  - Chose to constrain `category` to a fixed enum (`Food`, `Transport`, `Utilities`, `Entertainment`, `Health`, `Shopping`, `Other`) instead of leaving it as free text, to prevent near-duplicate categories.
  - Decided the category *filter* should be case-insensitive while category *creation* stays strict — a deliberate tradeoff between usability (a human is more likely to type a filter by hand) & data integrity (writes are more often machine-generated, so casing can be enforced there).
  - Added `description=` to all `Field()` declarations for cleaner auto-generated Swagger docs.
  - Added test comments explaining what each test actually checks.

## What I validated, tested, or changed & why

- Manually exercised every API endpoint myself through `/docs` before considering the implementation complete. This included:
  - Adding expenses with valid categories.
  - Attempting to add expenses with invalid categories (confirmed `422` responses).
  - Filtering using different category casing (`food`, `FOOD`, `Food`).
  - Filtering with an invalid category (confirmed `422` instead of a silent empty list).
  - Checking category totals.
  - Deleting expenses and verifying the results.
- Used Claude to generate the corresponding `pytest` test suite for the manual scenarios I had already verified myself, rather than writing all 18 test cases from scratch by hand.
- Ran `pytest tests/ -v` repeatedly on my own machine after every significant change, not just once at the end.
- Confirmed final test run: **18/18 tests passing**.

## AI suggestions I considered but didn't use & why

- Claude's first suggestion was to keep `category` as a free-text string. I pushed for turning it into a fixed enum instead, to prevent near-duplicate category values like "Food" vs "food" vs "Groceries" from fragmenting the data — even though it meant more validation code.
- When the enum made the category *filter* reject different casings (e.g. `?category=food`), the simpler fix on the table was to leave the filter strictly typed & case-sensitive, matching write behavior exactly. I pushed for normalizing casing manually instead (a try/except with `.title()`), so the filter stays forgiving on casing while still rejecting genuinely invalid categories — a deliberate usability tradeoff, not the simpler option.
- Search & monthly summary were both lower-effort bonus picks, but they reuse patterns (filtering) already shown elsewhere in the code. I chose Docker since it demonstrates a genuinely different skill (containerization) that nothing else in the submission covers.