"""Check a decline letter before anyone sees it. Plain word lists, no AI.

check(letter, reasons) returns a list of problems. An empty list means the letter passed.
"reasons" holds the names of the scorecard facts that really were the main reasons.
"""
import re

from letter_settings import LENDER

GAP = r"(?:(?!debt|credit|income|because|risk|purpose|reason)[^.;,\n]){0,40}?"  # a few words in the same part of a sentence
RELATIVE = r"(?:compared (?:with|to)|relative to|in relation to|against|next to|for|than|share of|part of|portion of|much of|most of)"
INCOME = r"\b(?:income|earn\w*|salary|wages?|your pay)\b"

# How each scorecard fact is usually talked about
FACTS = {
    "fico_range_low": r"credit (?:score|rating)|\bfico\b",
    "inq_last_6mths": r"credit (?:check|inquir|enquir|search|pull)|appl\w+ for (?:new |other |more )?credit",
    "loan_to_income": rf"\b(?:loan|amount|sum|borrow\w*)\b{GAP}(?:\b(?:large|larger|big|bigger|high|higher|too much)\b(?! risk)"
                      rf"|{RELATIVE}[^.;,\n]{{0,15}}{INCOME})",
    "dti": r"\bdebts?\b|\byou (?:already |still )?owe|existing (?:re)?payments|monthly (?:re)?payments",
    "purpose": r"\b(?:purpose|reason)s? (?:of|for|behind) (?:the |your |this |a )?(?:loan|borrowing)|loan purpose"
               r"|(?:purpose|reason) (?:that )?you (?:gave|chose|stated|listed)"
               r"|loans? (?:\w+ )?for (?:this|that|the same|your|similar)(?: \w+){0,2} (?:purpose|reason)"
               r"|(?:want|plan|planned|need)\w* to use the (?:loan|money)|what the (?:loan|money) (?:is|was) for",
    "home_ownership": r"\bhous(?:e|ing)\b|homeowner|home ownership|\brent\w*|mortgage|\byour home\b|living situation",
    "emp_years": r"\bjobs?\b|\bemploy\w*|work history|current (?:role|position)",
    "total_acc": r"credit accounts?|\baccounts\b|credit history",
}
PLAIN = {
    "fico_range_low": "credit score", "annual_inc": "yearly income", "dti": "debt payments",
    "inq_last_6mths": "recent credit checks", "loan_to_income": "loan size", "purpose": "loan reason",
    "home_ownership": "home", "emp_years": "years in job", "total_acc": "credit accounts",
}

# Things a letter must never say. Each has a plain name, for the list of problems.
BANNED = {
    "a personal trait": r"\bage\b|\baged\b|years? old|\bold(?:er)?\b|\byoung\w*|elderly|retire\w*|\brac(?:e|ial)\b"
        r"|ethnic\w*|skin colou?r|\bsex\b|gender|\b(?:fe)?male\b|\b(?:wo)?m[ae]n\b|religio\w*|church|muslim|christian"
        r"|jewish|hindu|\bfamily\b|marital|\b(?:un)?married\b|spouse|husband|\bwife\b|divorc\w*|\bchild\w*|\bkids?\b"
        r"|\bparent\w*|\bmother\b|\bfather\b|pregnan\w*|national origin|nationality|citizen\w*|immigra\w*|disab\w*"
        r"|\bhealth\b|illness",
    "a reason that is not on the scorecard": r"late payments?|missed (?:a )?payments?|paid late|bankrupt\w*"
        r"|\bcollections?\b|defaulted|\bcourt\b|savings|criminal|post ?code|zip code|neighbou?rhood|where you live"
        r"|unpaid|\bbills\b|credit limit|card balances?|utili[sz]ation|education",
    "a law": r"\blaws?\b|\blegal\w*|lawyer|regulations?\b|\bfederal\b",
    "contact details": r"@|https?:|www\.|\bcall us\b|\bphone\b|\be-?mail\b|\[|\]",
    "a promise": r"guarantee\w*|\bpromise\w*|\bwill (?:be approved|approve|qualify|accept)|you will (?:get|receive)"
        r"|would (?:approve|be approved)|say yes",
    "a hint of a later yes": r"\bthis time\b|at this point|at the moment|at present|right now|for now|time being"
        r"|currently (?:unable|not|cannot|can't)|(?:cannot|can't|not) currently|\bfuture\b|\blater\b|next time"
        r"|try again|re-?apply|apply(?:ing)? again|(?:if|once|when|until) your|welcome to apply|look forward"
        r"|come back|\bnot yet\b|another day|\bhope to\b|things change",
    "a person reviewing it": r"\bcareful(?:ly)?\b|with (?:great )?care\b|\bclosely\b|\bcloser? look|\bthorough\w*|\breview\w*"
        r"|our (?:team|staff|experts?)|\bofficers?\b|\bthought\b"
        r"|(?:look\w*(?! at)|read\w*|consider\w*|assess\w*|stud(?:y|ied)|examin\w*|evaluat\w*|went)(?: \w+){0,4}"  # plain "looked at" is fine
        r" (?:your|the|this) (?:loan )?(?:application|request|form|details)",
    "blame": r"your (?:own )?fault|careless\w*|irresponsib\w*|reckless\w*|you (?:have )?failed|you should have"
        r"|(?:bad|poor) (?:habits|choices|decisions)",
    "a reason that did not count": r"\bnot (?:a|the|one of the|part of the) (?:reason|factor|problem|concern|issue)"
        r"|(?:did|does) not (?:affect|count|matter)|no (?:effect|part|bearing|impact)|nothing to do with",
    "a reason the wrong way round": r"(?:credit (?:score|rating)|income) (?:is|was) (?:too |very |so )?(?:high|strong|good)\b"
        r"|debts? (?:is|are|was|were) (?:too |very |so )?(?:low|small)|loan (?:is|was) (?:too |very |so )?(?:low|small)"
        r"|(?:paid back|repaid) more often",
    "good news": r"congratulations|(?:pleased|happy) to (?:offer|approve|tell)|(?:has been|is|was) approved",
}
NUMBERS = (r"\d[\d,.]*|%|\bper ?cent\b|\b(?:two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|twenty|thirty"
           r"|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|million|dozen)\b")
DECLINED = (r"(?:unable|not able|cannot|can't|could not|not)\b[^.]{0,40}\b(?:approv\w*|offer|accept|agree|lend|provide)"
            r"|declin\w+|turn(?:ed)? down")


def facts_mentioned(text):
    """Which scorecard facts does this letter talk about?"""
    found = {name for name, words in FACTS.items() if re.search(words, text)}
    # "Income" alone is the income reason. "Compared with your income" belongs to debts or loan size,
    # unless the letter goes on to judge the income itself: "your income, which is low".
    for income in re.finditer(INCOME, text):
        words_before = re.split(r"[.;,\n]", text[:income.start()])[-1][-40:]
        judged = re.match(r",? (?:which|that|and it) (?:is|was)\b", text[income.end():])
        if judged or not re.search(rf"\b{RELATIVE}\b", words_before):
            found.add("annual_inc")
    return found


def check(letter, reasons):
    text = " ".join(letter.replace("’", "'").lower().split(" "))
    found, problems = facts_mentioned(text), []
    problems += [f"missing reason: {PLAIN[name]}" for name in reasons if name not in found]
    problems += [f"invented reason: {PLAIN[name]}" for name in PLAIN if name in found and name not in reasons]
    problems += [f"mentions {what}" for what, words in BANNED.items() if re.search(words, text)]
    if re.search(NUMBERS, text):  # we never give the AI a number, so any number is made up
        problems.append("contains a number we did not supply")
    if not re.search(DECLINED, text):
        problems.append("does not say the loan was declined")
    if LENDER.lower() not in text:
        problems.append(f"does not name {LENDER}")
    if len(text.split()) > 250:
        problems.append("too long")
    return problems
