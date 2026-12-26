"""Every setting for the decline letter, in one place."""

# From Google's docs, December 2026: current, on the free tier, and the fastest of its general models.
# https://ai.google.dev/gemini-api/docs/choosing-a-model
# "gemini-helium" was used before. It was often too slow: see reports/letter_test.md
MODEL = "gemini-3.5-flash-lite"
THINKING = "low"        # a short letter needs little thinking
MAX_TOKENS = 2000       # includes the model's thinking
TIMEOUT_SECONDS = 25    # the longest a visitor waits, for all tries together

# Limits, so visitors cannot use up the free quota. My own choices: Google shows the real
# quota only inside your account, at https://aistudio.google.com/rate-limit
LETTERS_PER_VISIT = 3   # starts again if the page is reloaded
LETTERS_PER_DAY = 10    # for all visitors together. Google seems to allow about 20 calls a day, and a letter can use 2
TRIES = 2               # each letter may ask the AI twice

LENDER = "Sample Lender"
KEY_NAME = "GEMINI_API_KEY"
PLACEHOLDER = "PASTE-YOUR-KEY-HERE"
