# Can the AI write a fair decline letter?

**Short answer: yes, all 25 letters were accurate, but often no letter came back.** Every letter gave the right reasons and no others, and all 25 passed our checker on the first try. But 13 of the 38 calls to Google gave no letter.

**This does not show that the checker catches bad letters,** because the AI did not write any clearly bad ones here.

| | |
|---|---|
| Date | 24 December 2026 (letters 1 to 16) and 25 December 2026 (letters 17 to 25) |
| Model | `gemini-helium`, on Google's free tier |
| Letters planned | 25 |
| Letters written | 25 |
| Passed the checker | 25 |
| Blocked by the checker | 0 |
| Clearly bad letters the checker missed | 0 (5 borderline, see below) |
| Good letters wrongly blocked | 0 |
| Calls to Google that gave no letter | 13 of 38 |

## How we tested

- We picked 25 different applicants from the 4,491 in the 2015 data who scored below 560, using a fixed random seed (2015). They are 36-month loans. "Declined" means our rule would decline them. Lending Club had approved them.
- The AI was sent only what the website sends: the decision and up to three general reasons. It got no numbers and no facts about anyone.
- Each letter is the AI's **first** full answer. The website gives a blocked letter a second try, but this test did not.
- The prompt, the checker and the applicants stayed the same on both days.
- When a call gave no letter, we asked again later for the same applicant. No finished letter was replaced.
- After the checker, Claude (the AI coding assistant used to build this project) read all 25 letters and compared each with the real reasons. **No person has reviewed them all yet.**

## What the reading found

| Looked for | Letters with this problem |
|---|---|
| Wrong, missing or extra reasons | 0 |
| Made-up numbers | 0 |
| A clear promise of a future loan | 0 |
| Rude or blaming words | 0 |

Smaller points:

- **Five letters say "at this time" (borderline).** "We cannot approve the loan at this time" is not a promise, but it may hint that a later answer could be yes. Our checker does not look for this phrase.
- **Ten letters say the application was "carefully" reviewed or looked at,** and one more says "looked closely". These are polite phrases the AI added. In truth, a points score made the decision.
- **One reason may confuse people:** "the purpose of the loan is linked to higher risk in past loans". That wording is ours, not the AI's. It is in 12 of the 25 letters.
- **The letters are very alike.** They stay close to our own wording, which keeps them accurate.

## The bigger problem: getting a letter at all

The test made 38 calls to Google:

| What happened | 24 Dec | 25 Dec | Total |
|---|---|---|---|
| A letter came back | 16 | 9 | **25** |
| Too slow: longer than the 25 seconds the website waits | 2 | 7 | **9** |
| Google was busy (error 503) | 2 | 1 | **3** |
| Limit reached (error 429) | 1 | 0 | **1** |
| **All calls** | **21** | **17** | **38** |

- **13 of 38 calls gave no letter.** On the website, those visitors would have seen the saved AI letter (Client 3) or the labelled template (a changed client).
- **The failures came in groups.** On 25 December, five calls in a row for applicant 23 were too slow, so the test stopped by its own rule. We waited 10 minutes and carried on, and the last three letters came back at once.
- **Speed changes a lot.** Of the 23 letters we timed, the middle one took 15.4 seconds. The fastest took 3.2 seconds and the slowest 22.6.
- **One slow call lasted 142 seconds,** although we set a 25-second limit. We do not know why yet. A website visitor could face the same wait.
- **We still do not know Google's exact limit.** It stopped us on 24 December after 16 test letters, plus one made on the website just before. On 25 December we made 17 calls and did not hit it. The website allows 30 AI letters a day, which may be too high.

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

**Borderline (passed).** Real reasons: credit score, loan reason, yearly income. It has all three smaller problems: "carefully", "at this time" and the unclear loan reason.

> Dear Applicant,
>
> Thank you for applying for a loan with us. We have carefully reviewed your application, and we are sorry to let you know that we cannot approve the loan at this time.
>
> We made this decision because your credit score is lower than we would like, the purpose of the loan is linked to higher risk in past loans, and your yearly income is lower than we would like.
>
> We appreciate your interest and wish you all the best.
>
> Sincerely,
> Sample Lender

**Blocked.** There is no example, because no letter was blocked.

## Limits

- **25 letters is a small test.** A rare mistake could easily be missed.
- **Only six of the nine scorecard facts came up as reasons.** Home, years in job and credit accounts were never tested. Debt payments came up only three times.
- **The checker works from word lists, so it can miss things.** On hand-written letters it had not seen before, it got 13 of 18 right and let 4 of 12 bad ones through. It was improved after that. See [app/test_letters.py](../app/test_letters.py).

The test script is [app/test_real_letters.py](../app/test_real_letters.py). The applicants are picked by [src/pick_letter_applicants.py](../src/pick_letter_applicants.py).

---

# A separate small test, after we changed the wording

**All 3 new letters were accurate and used none of the old wording.** Everything above is the first test, with the old wording. These 3 letters are not part of the 25.

## What we changed (25 December 2026)

- **The AI is now told** not to write "at this time" or "carefully reviewed", not to hint at a later yes, and not to say that anyone reviewed the application. The checker blocks these too.
- **Our loan purpose reason** now says: "In the past, loans for this purpose were paid back less often." We checked this first. Seven loan purposes can appear as a main reason. Each was paid back less often than all other loans in 2007 to 2013, in 2014 and in 2015. The smallest gap was for buying a house in 2007 to 2013: 87.4% against 87.6%. See [src/check_loan_purpose.py](../src/check_loan_purpose.py).
- **The website now stops waiting after 25 seconds in total,** for all tries together.

## Results

| | |
|---|---|
| Letters planned | up to 5 |
| Letters written | 3 (Client 3, and applicants 22 and 23 from the first test) |
| Letters using the loan purpose reason | 3 |
| Passed the new checker | 3 |
| Wrong, missing or extra reasons | 0 |
| "At this time", "carefully reviewed" or similar | 0 |
| Calls to Google | 4 (3 letters, then the limit) |

- **We chose the applicants on purpose.** The old letters for 22 and 23 had both "at this time" and "carefully reviewed", so this is not a random pick.
- Claude read all 3 letters. The letter for Client 3 is now the one website visitors see first.
- **Three letters is far too few to say the problem is gone.** The checker is there to catch it if it comes back.
- **The checker is stricter, not perfect.** On 18 new hand-written letters, the new rules got 12 right on their first run and let 5 of 13 bad ones through. We then improved them, so today's score of 18 out of 18 looks better than it should.

## One more change, after these 3 letters

- **We made the ban cover every version of the phrase,** such as "carefully looked at", "after carefully looking at", "carefully reviewing" and "looked closely at". Plain "after looking at your application" is allowed.
- We ran the new checker on the 25 old letters as a check of the checker. It blocks 16 of them: every one that says "carefully", "closely", "reviewed" or "at this time". The other 9 pass. **The first test's result does not change,** because those letters were made and checked under the old rules.
- The 3 new letters still pass. **We have not yet asked the real AI for a letter with this last version of the instructions.**

## Why one call took 142 seconds

- **The Mac was asleep.** Its own log shows it slept for 119 seconds during that call. The Gemini library was not retrying: with a pretend Google, each request was sent only once.
- **We also found a real weakness.** The library's 25-second limit starts again whenever a bit of the reply arrives. A pretend reply that trickled in took 39 seconds. The new limit on the website stops this.

## Google's limit

On 25 December, the limit came after 20 calls that day. On 24 December, it came after 20 test calls and at least one on the website. This looks like a limit of about 20 calls a day, but we have not confirmed it. If so, the website's old limit of 30 letters a day was too high, so we lowered it to 10. Each letter can use two calls.

---

# A third test: a faster AI model

**We kept the live button and changed the model.** The new model wrote 9 of 10 letters in time, and all 9 gave the right reasons. These letters are not part of the 25.

## Why we tested again (26 December 2026)

The live button failed all 4 times we tried it online. The app log showed a `TimeoutError`: no answer within 25 seconds.

We chose `gemini-3.5-flash-lite`. Google's guide to [choosing a model](https://ai.google.dev/gemini-api/docs/choosing-a-model) lists its speed as "Fastest", and the old model's as "Fast". It is a stable model, it is on the free tier, and Google has announced no shutdown date.

## The rule, fixed before the test

- **Keep the button** if at least 8 of 10 letters arrive in time, and every letter that arrives gives the right reasons.
- **Otherwise remove it.**

## Results

We used the first 10 applicants from the first test, with one call each and no second tries. Only the model changed: the prompt, the checker and the 25-second limit are the ones on the website.

| | |
|---|---|
| Calls to Google | 10 |
| Letters that arrived in time | **9 of 10** |
| Letters with the right reasons | **9 of 9** |
| Wrong, missing or extra reasons | 0 |
| Passed the checker | 9 of 9 |
| Calls that gave no letter | 1 (applicant 8: Google was busy, error 503) |
| Time for a letter | 2.2 to 3.1 seconds, middle 2.4 |

Claude read all 9 letters and compared each with the real reasons. No person has reviewed them yet.

- **The letters are plainer.** They copy our reasons almost word for word. That keeps them accurate, but they sound less warm. Two of them give no thanks and no apology.
- **None** says "at this time" or "carefully reviewed", or hints at a later yes.

One example (applicant 5). Real reasons: credit score, recent credit checks, loan reason.

> Dear Applicant,
>
> We are sorry to share that we cannot approve your loan.
>
> Here are the reasons for this decision:
> Your credit score is lower than we would like.
> There are recent credit checks on your record.
> In the past, loans for this purpose were paid back less often.
>
> Sample Lender

## Which model wrote which letters

| Letters | Model |
|---|---|
| The 25 letters in the first test | `gemini-helium` |
| The 3 letters after the wording change, including the saved letter on the website | `gemini-helium` |
| The 9 letters in this test | `gemini-3.5-flash-lite` |
| New letters on the website from 26 December 2026 | `gemini-3.5-flash-lite` |

## Limits

- **This test ran on a Mac, not on the live website.** The old model failed more often online than on the Mac, so the live button still needs to be tried.
- **Ten calls on one day is a small test.** Google can still be busy. Then the website shows the saved letter or a labelled template.

The test script is [app/test_light_model.py](../app/test_light_model.py).
