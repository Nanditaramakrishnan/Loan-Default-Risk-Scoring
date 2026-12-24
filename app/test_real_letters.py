"""Ask the real AI for one letter for each picked applicant, and check it. This uses the free quota.

Run from the app folder, after src/pick_letter_applicants.py:  .venv/bin/python test_real_letters.py

Each applicant gets one try, so this is the AI's first score. (The website gives a failed letter a second try.)
Letters are saved in outputs/letter_test/letters.json, which Git ignores. Run it again to carry on after a stop.
"""
import json
import time
from pathlib import Path

import streamlit as st

import letter
import letter_settings as cfg
from letter_checker import check

FOLDER = Path(__file__).parent.parent / "outputs" / "letter_test"
PAUSE = 12         # seconds between calls, to stay inside the free limit
LONG_PAUSE = 60    # seconds to wait after Google was slow or busy
FAILS_IN_A_ROW = 5  # stop after this many slow or busy replies in a row
MOST_CALLS = 45    # never make more calls than this, whatever happens


def load(name):
    file = FOLDER / name
    return json.loads(file.read_text()) if file.exists() else {}


def main():
    reasons = json.loads((FOLDER / "reasons.json").read_text())
    done, calls = load("letters.json"), load("calls.json") or []
    waiting = [number for number in range(1, len(reasons) + 1) if str(number) not in done]
    fails = 0
    while waiting and fails < FAILS_IN_A_ROW and len(calls) < MOST_CALLS:
        number = waiting[0]
        why, start = reasons[number - 1], time.time()
        try:
            text = letter.ask_ai(st.secrets[cfg.KEY_NAME], why)
            result = "letter"
        except Exception as error:  # show only the kind of error and its code, never the message, to protect the key
            code = getattr(error, "status_code", None) or getattr(error, "code", None)
            busy = "too slow" if "Timeout" in type(error).__name__ else "busy" if str(code).startswith("5") else None
            result = busy or f"{type(error).__name__}, code {code}"
        calls.append({"applicant": number, "result": result, "seconds": round(time.time() - start, 1)})
        (FOLDER / "calls.json").write_text(json.dumps(calls, indent=1))
        if result == "letter":
            done[str(number)] = {"reasons": why, "letter": text, "problems": check(text, why)}
            (FOLDER / "letters.json").write_text(json.dumps(done, indent=1))
            waiting.pop(0)
            fails = 0
            result = "blocked" if done[str(number)]["problems"] else "passed"
        elif busy:
            fails += 1
        else:  # a limit, a wrong key or anything else
            print(f"{number}: STOPPED. {result}")
            break
        print(f"{number}: {result} ({calls[-1]['seconds']} seconds)", flush=True)
        time.sleep(LONG_PAUSE if fails else PAUSE)
    print(f"{len(done)} of {len(reasons)} letters are done.")


if __name__ == "__main__":
    main()
