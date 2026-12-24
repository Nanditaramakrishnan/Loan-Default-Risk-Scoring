# Can the AI write a fair decline letter?

**Short answer: all 16 letters we got were accurate, but the test is not finished.** Google's free limit stopped it at 16 of the planned 25. Every letter gave the right reasons and no others, and all 16 passed our checker on the first try.

**This does not show that the checker catches bad letters,** because the AI did not write any clearly bad ones here.

| | |
|---|---|
| Date | 24 December 2026 |
| Model | `gemini-helium`, on Google's free tier |
| Letters planned | 25 |
| Letters written | 16 |
| Passed the checker | 16 |
| Blocked by the checker | 0 |
| Clearly bad letters the checker missed | 0 (1 borderline, see below) |
| Good letters wrongly blocked | 0 |

## How we tested

- We picked 25 different applicants from the 4,491 in the 2015 data who scored below 560, using a fixed random seed (2015). They are 36-month loans. "Declined" means our rule would decline them. Lending Club had approved them.
- The AI was sent only what the website sends: the decision and up to three general reasons. It got no numbers and no facts about anyone.
- Each letter is the AI's **first** full answer. The website gives a blocked letter a second try, but this test did not.
- The prompt and the checker were not changed during the test.
- After the checker, Claude (the AI coding assistant used to build this project) read all 16 letters and compared each with the real reasons. **No person has reviewed them all yet.**

## What the reading found

| Looked for | Letters with this problem |
|---|---|
| Wrong, missing or extra reasons | 0 |
| Made-up numbers | 0 |
| A clear promise of a future loan | 0 |
| Rude or blaming words | 0 |

Smaller points:

- **One letter says "at this time" (borderline).** "We cannot approve the loan at this time" is not a promise, but it may hint that a later answer could be yes. Our checker does not look for this phrase.
- **Six letters say the application was "carefully" reviewed or looked at.** That is a polite phrase the AI added. In truth, a points score made the decision.
- **One reason may confuse people:** "the purpose of the loan is linked to higher risk in past loans". That wording is ours, not the AI's. It is in 9 of the 16 letters.
- **The letters are very alike.** They stay close to our own wording, which keeps them accurate.

## The bigger problem: getting a letter at all

The test made 21 calls to Google:

| What happened | Calls |
|---|---|
| A letter came back | 16 |
| Too slow: longer than the 25 seconds the website waits | 2 |
| Google was busy (error 503) | 2 |
| Limit reached (error 429), so we stopped | 1 |

- **Before the limit, 4 of 20 calls gave no letter.** On the website, each of those visitors would have seen the template letter.
- **Letters are slow.** Of the 14 we timed, the middle one took 16.6 seconds.
- **The website allows 30 AI letters a day, which looks too high.** Google stopped us after 16 test letters, plus one we made on the website just before. We do not know if this was a daily limit or a shorter one.

## Three example letters

**Good (passed).** Real reasons: credit score, loan reason, debt payments.

> Dear Applicant,
>
> Thank you for applying for a loan with us. We are sorry to let you know that we cannot approve your loan.
>
> We made this choice because your credit score is lower than we would like. Also, the purpose of the loan is linked to higher risk in past loans. In addition, your debt payments are high compared with your income.
>
> We understand this is disappointing news, and we appreciate your time and patience.
>
> Sincerely,
> Sample Lender

**Borderline (passed).** Real reasons: credit score, yearly income, loan size. The words "at this time" are the problem.

> Dear Applicant,
>
> Thank you for applying for a loan with us. We have reviewed your application, and we are sorry to let you know that we cannot approve the loan at this time.
>
> We made this decision because your credit score is lower than we would like, your yearly income is lower than we would like, and the loan is large compared with your income.
>
> We know this is disappointing news, and we appreciate your interest in Sample Lender.
>
> Sample Lender

**Blocked.** There is no example, because no letter was blocked.

## Limits

- **16 letters is a small test,** and 9 are still to do. A rare mistake could easily be missed.
- **Only six of the nine scorecard facts came up as reasons.** Home, years in job and credit accounts were never tested. Debt payments came up once.
- **The checker works from word lists, so it can miss things.** On hand-written letters it had not seen before, it got 13 of 18 right and let 4 of 12 bad ones through. It was improved after that. See [app/test_letters.py](../app/test_letters.py).

To finish the test when the limit resets, run `.venv/bin/python test_real_letters.py` from the `app` folder. It carries on from letter 17. The applicants are picked by [src/pick_letter_applicants.py](../src/pick_letter_applicants.py).
