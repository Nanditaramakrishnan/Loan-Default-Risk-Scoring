"""Write the decline letter. Code picks the reasons, the AI only puts them into words, and code checks the result."""
import time
from queue import Empty, Queue
from threading import Thread

from google import genai

import letter_settings as cfg
from letter_checker import check

# Safe, plain descriptions. These and the decision are all the AI ever sees: no numbers, and nothing people typed.
DESCRIPTIONS = {
    "fico_range_low": "Your credit score is lower than we would like.",
    "annual_inc": "Your yearly income is lower than we would like.",
    "dti": "Your debt payments are high compared with your income.",
    "inq_last_6mths": "There are recent credit checks on your record.",
    "loan_to_income": "The loan is large compared with your income.",
    "purpose": "In the past, loans for this purpose were paid back less often.",
    "home_ownership": "Your housing situation is linked to higher risk in past loans.",
    "emp_years": "Your time in your current job is shorter than we would like, or was not given.",
    "total_acc": "You have had fewer credit accounts than we would like.",
}

FAILED_CHECKS = "The AI's letters did not pass our checks."  # why a template was used

RULES = f"""You write short letters for {cfg.LENDER}, a made-up lender, telling a person their loan was declined.
Write a polite, kind letter in simple words, under 150 words. Start with "Dear Applicant," and end with "{cfg.LENDER}".
Say clearly that we cannot approve the loan.
Give every reason in the list, close to its own wording, and no other reason. Do not mention anything else about
the person, or say that something was not a reason.
Do not blame the person or give advice. Do not promise anything about the future.
Do not write "at this time", or anything else that hints the answer could be yes later.
Do not say that anyone reviewed or considered the application, or that it was looked at carefully or closely. For
example, never write "carefully reviewed", "carefully reviewing", "carefully looked at", "after carefully looking at" or
"looked closely at". Plain "after looking at your application" is fine.
Do not write any numbers, not even as words. Do not count the reasons.
Do not mention laws, rights, contact details, or personal traits such as age, race, sex, religion or family.
Write plain text only, with no headings, no brackets and no blanks to fill in."""


def ask_ai(key, reasons, problems=()):
    """Ask Gemini for one letter. Raises an error if it is unavailable."""
    request = "Decision: declined\nReasons:\n" + "\n".join(f"- {DESCRIPTIONS[name]}" for name in reasons)
    if problems:
        request += "\n\nAn earlier letter was rejected for these problems. Avoid them:\n" + "\n".join(
            f"- {problem}" for problem in problems)
    # One attempt only: the library would otherwise repeat a failed call and use up the free quota
    options = {"retry_options": {"attempts": 1}}
    with genai.Client(api_key=key, http_options=options) as client:
        answer = client.interactions.create(
            model=cfg.MODEL, system_instruction=RULES, input=request, store=False, timeout=cfg.TIMEOUT_SECONDS,
            generation_config={"thinking_level": cfg.THINKING, "max_output_tokens": cfg.MAX_TOKENS})
    return (answer.output_text or "").strip()


def log_failure(error):
    """Write one line in the app log: only the kind of error and its code. Never the message, which could hold the key."""
    code = getattr(error, "status_code", None) or getattr(error, "code", None)
    print(f"LETTER CALL FAILED: {type(error).__name__}, code {code if isinstance(code, int) else 'none'}", flush=True)


def ask_in_time(key, reasons, problems, seconds):
    """Ask the AI, but never wait longer than this. Returns None if it failed or took too long.

    The library's own limit starts again each time a bit of the reply arrives, so a slow reply could go on and on.
    Here the AI is asked in the background, and we stop waiting when the time is up."""
    answers = Queue()

    def ask():
        try:
            answers.put(ask_ai(key, reasons, problems))
        except Exception as error:  # any failure means "unavailable"
            answers.put(error)

    Thread(target=ask, daemon=True).start()
    try:
        answer = answers.get(timeout=max(seconds, 0))
    except Empty:
        answer = TimeoutError()  # we stopped waiting
    if isinstance(answer, Exception):
        log_failure(answer)
        return None
    return answer


def template(reasons):
    """A plain letter that needs no AI."""
    listed = "\n".join(f"- {DESCRIPTIONS[name]}" for name in reasons)
    return (f"Dear Applicant,\n\nThank you for applying to {cfg.LENDER}. We are sorry, but we cannot approve your loan."
            f"\n\nThese are the main reasons:\n{listed}\n\nWe know this is not the news you hoped for. "
            f"Thank you for thinking of us.\n\nKind regards,\n{cfg.LENDER}")


def write_letter(key, reasons):
    """Return the letter, and why a template was used (None if the AI wrote it)."""
    if not key or key == cfg.PLACEHOLDER:
        return template(reasons), "The AI is not set up yet."
    problems, stop_at = [], time.monotonic() + cfg.TIMEOUT_SECONDS  # one time limit for all the tries together
    for _ in range(cfg.TRIES):
        letter = ask_in_time(key, reasons, problems, stop_at - time.monotonic())
        if letter is None:
            return template(reasons), "The AI is not available right now."
        problems = check(letter, reasons)
        if not problems:
            return letter, None
    return template(reasons), FAILED_CHECKS
