"""Test a faster, lighter AI model: one letter for each of the first 10 applicants of the first test. Uses the free quota.

Run from the app folder, after src/pick_letter_applicants.py:  .venv/bin/python test_light_model.py

Only the model changes: same prompt, checker and 25-second limit as the website. One call each, no second tries.
The rule, fixed before the test: keep the live button only if at least 8 of 10 letters arrive in time, and every
letter that arrives gives the right reasons. Letters are saved in a file Git ignores.
"""
import json
import time
from pathlib import Path

import streamlit as st

import letter
import letter_settings as cfg
from letter_checker import check

MODEL = "gemini-3.5-flash-lite"  # https://ai.google.dev/gemini-api/docs/choosing-a-model
FOLDER = Path(__file__).parent.parent / "outputs" / "letter_test"
FILE = FOLDER / "light_model.json"
PEOPLE = 10
PAUSE = 5  # seconds between calls


def main():
    if FILE.exists():
        raise SystemExit("This test was already run. Its letters are in outputs/letter_test/light_model.json.")
    reasons = json.loads((FOLDER / "reasons.json").read_text())[:PEOPLE]
    cfg.MODEL, results, errors = MODEL, [], []
    letter.log_failure = errors.append  # keep the error here, to note its kind and code. Never its message
    for number, why in enumerate(reasons, 1):
        errors.clear()
        start = time.monotonic()
        text = letter.ask_in_time(st.secrets[cfg.KEY_NAME], why, (), cfg.TIMEOUT_SECONDS)
        seconds = round(time.monotonic() - start, 1)
        code = getattr(errors[0], "status_code", None) if errors else None
        result = f"{type(errors[0]).__name__}, code {code}" if errors else "letter"
        results.append({"applicant": number, "result": result, "seconds": seconds, "reasons": why, "letter": text,
                        "problems": check(text, why) if text is not None else None})
        FILE.write_text(json.dumps(results, indent=1))
        print(f"{number}: {result}, {seconds} seconds, problems: {results[-1]['problems']}", flush=True)
        if code and code < 500:
            print("STOPPED: the free limit, or Google refused the request.")
            break
        time.sleep(PAUSE)
    print(f"{sum(row['result'] == 'letter' for row in results)} of {PEOPLE} letters, {len(results)} calls.")


if __name__ == "__main__":
    main()
