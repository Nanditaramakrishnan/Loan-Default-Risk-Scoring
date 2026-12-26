"""A small test of the real AI after the wording change of 25 December 2026. This uses the free quota.

Run from the app folder:  .venv/bin/python test_new_wording.py

Client 3, then four applicants from the first test. We chose those four because their old letters said "at this time",
so this is not a random pick. Each gets one try, with the website's 25-second limit. Saved in a file Git ignores.
"""
import json
import time
from pathlib import Path

import streamlit as st

import letter
import letter_settings as cfg
from letter_checker import check

FOLDER = Path(__file__).parent.parent / "outputs" / "letter_test"
FILE = FOLDER / "new_wording.json"
APPLICANTS = [22, 23, 20, 21]  # their numbers in the first test
MOST_CALLS = 8
PAUSE, LONG_PAUSE = 12, 60     # seconds between calls, and after a call that gave no letter


def main():
    FOLDER.mkdir(parents=True, exist_ok=True)
    people = {"Client 3": ["fico_range_low", "inq_last_6mths", "purpose"]}
    if (FOLDER / "reasons.json").exists():
        old = json.loads((FOLDER / "reasons.json").read_text())
        people.update({f"Applicant {number}": old[number - 1] for number in APPLICANTS})
    else:
        print("SKIPPED the four applicants: outputs/letter_test/reasons.json is missing. It is not on GitHub.\n"
              "To make it, run src/pick_letter_applicants.py, which needs the loan data. Testing only Client 3.")
    saved = json.loads(FILE.read_text()) if FILE.exists() else {"calls": [], "letters": {}}
    real_ask, failure = letter.ask_ai, []

    def ask_and_note(*details):  # note only the kind of error and its code, never the message, to protect the key
        try:
            return real_ask(*details)
        except Exception as error:
            code = getattr(error, "status_code", None) or getattr(error, "code", None)
            failure.append("too slow" if "Timeout" in type(error).__name__ else f"{type(error).__name__}, code {code}")
            raise

    letter.ask_ai = ask_and_note
    while len(saved["calls"]) < MOST_CALLS and len(saved["letters"]) < len(people):
        who = next(name for name in people if name not in saved["letters"])
        failure.clear()
        start = time.monotonic()
        text = letter.ask_in_time(st.secrets[cfg.KEY_NAME], people[who], (), cfg.TIMEOUT_SECONDS)
        result = "letter" if text is not None else failure[0] if failure else "too slow"
        saved["calls"].append({"who": who, "result": result, "seconds": round(time.monotonic() - start, 1)})
        if text is not None:
            saved["letters"][who] = {"reasons": people[who], "letter": text, "problems": check(text, people[who])}
        FILE.write_text(json.dumps(saved, indent=1))
        print(saved["calls"][-1], saved["letters"].get(who, {}).get("problems"), flush=True)
        if text is None and result != "too slow" and "code 5" not in result:
            print("STOPPED: a limit or another error.")
            break
        time.sleep(PAUSE if text is not None else LONG_PAUSE)
    print(f"{len(saved['letters'])} of {len(people)} letters, {len(saved['calls'])} calls.")


if __name__ == "__main__":
    main()
