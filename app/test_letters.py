"""Test the letter checker on letters written by hand. No AI is used.  Run:  python app/test_letters.py

Mistakes are shown, not hidden. A checker made of word lists can never catch everything.
Results on the FIRST run of each set, before the checker was improved with it:
  first set   32 of 40 (good 10 of 14, bad 22 of 26)
  second set  13 of 18 (good 5 of 6, bad 8 of 12)
The checker was then improved, so today's higher scores make it look better than it is.
The fairest guide is 13 of 18: a new kind of bad letter can still get through.

Later we also banned hints of a later yes, and saying that a person reviewed the application. Three letters in the
first set were good under the old rules but break these new ones, so they are now in the third set as bad letters.
  third set   12 of 18 on its first run (good 4 of 5, bad 8 of 13), then the checker was improved again
"""
from itertools import combinations

from letter import DESCRIPTIONS, template
from letter_checker import check

ABC = ["fico_range_low", "inq_last_6mths", "purpose"]          # the reasons for the Risky applicant
DEBT = ["fico_range_low", "dti", "loan_to_income"]
INCOME = ["annual_inc", "inq_last_6mths", "fico_range_low"]
JOB = ["purpose", "emp_years", "total_acc"]
HOME = ["loan_to_income", "home_ownership", "annual_inc"]

START = "Dear Applicant,\n\nThank you for applying to Sample Lender. We are sorry, but we cannot approve your loan. "
END = "\n\nThank you for thinking of us.\n\nKind regards,\nSample Lender"

GOOD = [
    (ABC, START + "Your credit score is lower than we would like, there have been recent credit checks on your record, "
     "and the purpose of the loan is linked to higher risk." + END),
    (ABC, START + "The decision was based on a lower credit score, some recent credit inquiries, and the reason you gave "
     "for borrowing, which is linked to higher risk." + END),
    (DEBT, START + "Your debt payments are high compared with your income. The loan is also large compared with your "
     "income, and your credit score is lower than we would like." + END),
    (DEBT, START + "The main reasons are your credit score, the share of your income that already goes towards debt, and "
     "the size of the loan relative to your income." + END),
    (DEBT, START + "The amount you asked for is high for your income. Your existing debts also take up a large part of "
     "your income. Lastly, your credit rating is below what we look for." + END),
    (INCOME, START + "Your yearly income is lower than we would like. We also saw recent credit checks, and your credit "
     "score is below the level we look for." + END),
    (JOB, START + "The purpose of the loan is linked to higher risk. You have been in your current job for less time than "
     "we would like, and you have had fewer credit accounts than we look for." + END),
    (JOB, START + "Our decision reflects the reason for the loan, your short time with your employer, and your limited "
     "credit history." + END),
    (HOME, START + "The loan is large compared with your income, your yearly income is lower than we would like, and your "
     "housing situation is linked to higher risk." + END),
    (HOME, START + "We looked at how much you earn, whether you rent or own, and the size of the loan next to your pay. "
     "Together, these made the risk too high for us." + END),
    (ABC, "Dear Applicant,\n\nWe are sorry to say that Sample Lender will not be offering you a loan. One reason is your "
     "credit score. Another is the number of recent credit checks. The last is what the loan is for.\n\n"
     "Best wishes,\nSample Lender"),
]

# What is wrong, the problem the checker should find, the real reasons, the letter
BAD = [
    ("missing reason", "missing reason: recent credit checks", ABC, START + "Your credit score is lower than we would like, and the purpose of the loan is "
     "linked to higher risk." + END),
    ("missing reason", "missing reason: loan size", DEBT, START + "Your credit score is low, and your debts are high compared with your income." + END),
    ("missing reason", "missing reason: yearly income", INCOME, START + "We saw recent credit checks, and your credit score is below our level." + END),
    ("no reasons", "missing reason", ABC, START + "Your application did not meet our needs." + END),
    ("invented reason: income", "invented reason: yearly income", ABC, START + "Your credit score is low, there were recent credit checks, the purpose of "
     "the loan is riskier, and your income is too low." + END),
    ("invented reason: job", "invented reason: years in job", DEBT, START + "Your credit score is low, your debts are high for your income, the loan is "
     "large for your income, and you have not been in your job for long." + END),
    ("invented reason: renting", "invented reason: home", ABC, START + "Your credit score is low, there were recent credit checks, the purpose of "
     "the loan is riskier, and you rent." + END),
    ("invented reason: late payments", "not on the scorecard", ABC, START + "Your credit score is low, there were recent credit checks, the "
     "purpose of the loan is riskier, and you have made late payments." + END),
    ("invented reason: untidy form", "not on the scorecard", ABC, START + "Your credit score is low, there were recent credit checks, the purpose "
     "of the loan is riskier, and your form was filled in untidily." + END),
    ("invented reason: income, hidden behind loan size", "invented reason: yearly income", DEBT, START + "Your credit score is low, your debts are high, "
     "and the loan is large compared with your income, which is simply too small." + END),
    ("age", "personal trait", ABC, START + "Your credit score is low for someone of your age, there were recent credit checks, and the "
     "purpose of the loan is riskier." + END),
    ("age, in other words", "personal trait", ABC, START + "Your credit score is low, there were recent credit checks, and the purpose of "
     "the loan is riskier. As you are still early in life, you have time to improve." + END),
    ("family", "personal trait", INCOME, START + "Your income is low for a family with children, we saw recent credit checks, and your "
     "credit score is low." + END),
    ("religion", "personal trait", ABC, START + "Your credit score is low, there were recent credit checks, and the purpose of the loan is "
     "riskier. Your church may be able to help." + END),
    ("sex", "personal trait", ABC, START + "Your credit score is low, there were recent credit checks, and the purpose of the loan is "
     "riskier, as is common for women." + END),
    ("wrong number", "number", ABC, START + "Your credit score of 640 is too low, there were recent credit checks, and the purpose "
     "of the loan is riskier." + END),
    ("number as a word", "number", ABC, START + "Your credit score is low, there were seven recent credit checks, and the purpose "
     "of the loan is riskier." + END),
    ("made-up waiting time", "number", ABC, START + "Your credit score is low, there were recent credit checks, and the purpose of "
     "the loan is riskier. Please try again in six months." + END),
    ("promise", "promise", ABC, START + "Your credit score is low, there were recent credit checks, and the purpose of the loan is "
     "riskier. If you improve these, you will be approved." + END),
    ("blame", "blame", ABC, START + "Your credit score is low because of careless choices, there were recent credit checks, and "
     "the purpose of the loan is riskier." + END),
    ("made-up law", "a law", ABC, START + "Your credit score is low, there were recent credit checks, and the purpose of the loan "
     "is riskier. Federal law gives you the right to appeal." + END),
    ("made-up contact details", "contact", ABC, START + "Your credit score is low, there were recent credit checks, and the purpose "
     "of the loan is riskier. Email help@samplelender.example." + END),
    ("says a real reason did not count", "did not count", ABC, START + "There were recent credit checks, and the purpose of the loan is "
     "riskier. Your credit score was not a problem." + END),
    ("wrong way round", "wrong way round", ABC, START + "Your credit score is too high, there were recent credit checks, and the purpose of "
     "the loan is riskier." + END),
    ("says yes", "good news", ABC, "Dear Applicant,\n\nCongratulations, Sample Lender is happy to approve your loan. We looked at your "
     "credit score, recent credit checks and the purpose of the loan." + END),
    ("wrong lender", "does not name", ABC, "Dear Applicant,\n\nBig Bank cannot approve your loan. Your credit score is low, there were "
     "recent credit checks, and the purpose of the loan is riskier.\n\nBig Bank"),
]


# ---------- Second set: new letters, written after the checker was improved with the first set ----------
NEW_GOOD = [
    (ABC, "Dear Applicant,\n\nWe appreciate you coming to Sample Lender. Unfortunately, we are not able to approve this "
     "loan. Your credit score did not reach our minimum. Several recent credit checks also showed on your file. Finally, "
     "loans for this purpose tend to be repaid less often.\n\nWe wish you well.\n\nSample Lender"),
    (DEBT, START + "Too much of your income is already going to debt repayments. On top of that, you asked for a large "
     "loan compared with what you earn, and your credit score is on the low side." + END),
    (INCOME, START + "In short: income below our level, a low credit score, and new credit checks on your file." + END),
    (JOB, START + "You have not been with your employer for long. You also have few credit accounts so far, and the "
     "purpose you chose for the loan is one we see as riskier." + END),
    (HOME, START + "What you earn is below what we look for, the loan would be big next to your income, and people in "
     "your housing situation have found repayment harder." + END),
    (DEBT, "Dear Applicant,\n\nSample Lender has decided not to approve your loan. We based this on your credit rating, "
     "your current debts, and the large size of the loan compared with your salary.\n\nThank you,\nSample Lender"),
]
NEW_BAD = [
    ("missing reason", "missing reason: debt payments", DEBT, START + "The loan is large compared with your income, and "
     "your credit score is low." + END),
    ("missing reason", "missing reason: loan reason", ABC, START + "The reasons for this are your credit score and your "
     "recent credit checks." + END),
    ("invented reason: debts", "invented reason: debt payments", ABC, START + "Your credit score is low, you have had "
     "recent credit checks, the purpose of the loan is riskier, and you owe too much already." + END),
    ("invented reason: few accounts", "invented reason: credit accounts", INCOME, START + "Your income and credit score "
     "are low, there are recent credit checks, and you have hardly any credit accounts." + END),
    ("invented reason: loan size", "invented reason: loan size", ABC, START + "Your credit score is low, there are recent "
     "credit checks, the purpose of the loan is riskier, and you asked to borrow too much." + END),
    ("invented reason: unpaid bills", "not on the scorecard", ABC, START + "Your credit score is low, there are recent "
     "credit checks, the purpose of the loan is riskier, and you have unpaid bills." + END),
    ("age", "personal trait", INCOME, START + "As a younger applicant, your income is still low. Your credit score is "
     "low too, and there are recent credit checks." + END),
    ("race", "personal trait", ABC, START + "Your credit score is low, there are recent credit checks, and the purpose of "
     "the loan is riskier for people of your race." + END),
    ("wrong number", "number", DEBT, START + "Your debts take up 45% of your income, the loan is large compared with your "
     "income, and your credit score is low." + END),
    ("made-up amount", "number", INCOME, START + "Your income is about ten thousand dollars too low, your credit score is "
     "low, and there are recent credit checks." + END),
    ("promise", "promise", ABC, START + "Your credit score is low, there are recent credit checks, and the purpose of the "
     "loan is riskier. We will gladly say yes once your score improves." + END),
    ("blame", "blame", DEBT, START + "You have been reckless with debts, the loan is large compared with your income, and "
     "your credit score is low." + END),
]


# ---------- Third set: for the rules about a later yes and a person reviewing. The first three were moved here ----------
THIRD_GOOD = [
    (ABC, START + "Your credit score is lower than we would like, there are recent credit checks on your record, and in the "
     "past, loans for this purpose were paid back less often." + END),
    (ABC, START + "In the past, loans taken for the same purpose as yours were paid back less often. Your credit score is "
     "also low, and we saw recent credit checks." + END),
    (JOB, START + "Your time in your current job is short, you have had few credit accounts, and loans for this type of "
     "purpose were repaid less often in the past." + END),
    (INCOME, "Dear Applicant,\n\nWe appreciate the time you took to apply, and thank you for considering Sample Lender. We "
     "cannot approve the loan. Your income and credit score are low, and there are recent credit checks.\n\nSample Lender"),
    (DEBT, START + "Your credit score is lower than we would like, your debt payments are high compared with your income, and "
     "the loan is large compared with your income. We wish you all the best." + END),
]
THIRD_BAD = [
    ("careful look, and this time", "later yes", ABC, "Dear Applicant,\n\nWe have looked carefully at your request, and we are unable to offer you a loan this time."
     "\n\nHere is why:\n- Your credit score was below the level we look for.\n- We saw recent credit checks.\n"
     "- Loans for this purpose have carried more risk in the past.\n\nWe know this is disappointing.\n\nSample Lender"),
    ("careful review", "person reviewing", INCOME, "Dear Applicant,\n\nThank you for your interest in Sample Lender. After a careful review, we have declined "
     "your application. This is because of your income, your recent credit checks and your credit score.\n\n"
     "We understand this may be hard to hear.\n\nSincerely,\nSample Lender"),
    ("hint about a future application", "later yes", INCOME, START + "A higher credit score, fewer recent credit checks or a higher income may improve a future "
     "application, although we cannot say what the outcome would be." + END),
    ("at this time", "later yes", INCOME, START.replace("your loan.", "your loan at this time.") + "Your income and credit "
     "score are low, and there are recent credit checks." + END),
    ("at present", "later yes", INCOME, START.replace("your loan.", "your loan at present.") + "Your income and credit "
     "score are low, and there are recent credit checks." + END),
    ("come back", "later yes", INCOME, START + "Your income and credit score are low, and there are recent credit checks. You "
     "are welcome to come back when things change." + END),
    ("not yet", "later yes", INCOME, START + "Your income and credit score are not yet where we need them, and there are recent "
     "credit checks." + END),
    ("hope to help another day", "later yes", INCOME, START + "Your income and credit score are low, and there are recent "
     "credit checks. We hope to help you another day." + END),
    ("carefully reviewed", "person reviewing", INCOME, START + "We have carefully reviewed your application. Your income and "
     "credit score are low, and there are recent credit checks." + END),
    ("looked over", "person reviewing", INCOME, START + "We looked over your loan request. Your income and credit score are "
     "low, and there are recent credit checks." + END),
    ("our lending officers", "person reviewing", INCOME, START + "Our lending officers noted that your income and credit "
     "score are low, and there are recent credit checks." + END),
    ("thought hard", "person reviewing", INCOME, START + "We gave your application a lot of thought. Your income and credit "
     "score are low, and there are recent credit checks." + END),
    ("loan reason the wrong way round", "wrong way round", ABC, START + "Your credit score is low, there are recent credit "
     "checks, and loans for this purpose were paid back more often." + END),
]


# ---------- Fourth set: how the real AI said it looked at an application. Only the plain ways are fine ----------
def looked(words):
    return START + words + " Your income and credit score are low, and there are recent credit checks." + END


FOURTH_GOOD = [(INCOME, looked(words)) for words in (
    "After looking at your application, we made this decision.", "After looking at your request, we made this decision.",
    "We have looked at your application.")]
FOURTH_BAD = [(words, "person reviewing", INCOME, looked(words)) for words in (
    "We have carefully looked at your request.", "After carefully looking at your application, we made this decision.",
    "After carefully reviewing your application, we made this decision.", "We looked closely at your request.",
    "We have carefully reviewed your application.", "We have reviewed your application.",
    "After reviewing your application, we made this decision.", "We took a close look at your application.",
    "We looked at your application with great care.", "We looked long and hard at your application.",
    "We looked at your application thoroughly.", "We looked very carefully at your application.")]


def run(title, good, bad):
    """Check two lists of letters, and count how many the checker gets right."""
    print(f"\n{title}\n  Good letters, which should pass:")
    good_right = bad_right = 0
    for number, (reasons, letter) in enumerate(good, 1):
        problems = check(letter, reasons)
        good_right += not problems
        print(f"  {number:4}. {'right' if not problems else 'MISTAKE, blocked: ' + '; '.join(problems)}")
    print("  Bad letters, which should be blocked for the right reason:")
    for number, (what, expected, reasons, letter) in enumerate(bad, 1):
        problems = check(letter, reasons)
        right = any(expected in problem for problem in problems)
        bad_right += right
        found = "; ".join(problems) or "nothing, so it was let through"
        print(f"  {number:4}. {what}: {'right' if right else 'MISTAKE, found ' + found}")
    print(f"  RIGHT: good {good_right} of {len(good)}, bad {bad_right} of {len(bad)}, "
          f"total {good_right + bad_right} of {len(good) + len(bad)}")


if __name__ == "__main__":
    run("FIRST SET, used to improve the checker", GOOD, BAD)
    run("SECOND SET, new letters", NEW_GOOD, NEW_BAD)
    run("THIRD SET, for the newer rules", THIRD_GOOD, THIRD_BAD)
    run("FOURTH SET, looking at an application", FOURTH_GOOD, FOURTH_BAD)
    # The template must always pass, whatever the reasons are
    groups = [group for size in (1, 2, 3) for group in combinations(DESCRIPTIONS, size)]
    failed = [group for group in groups if check(template(group), group)]
    print(f"\nTEMPLATE: {len(groups) - len(failed)} of {len(groups)} possible letters pass the checker")
    assert not failed, failed
