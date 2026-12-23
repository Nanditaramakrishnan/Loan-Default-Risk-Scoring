# Who defaults? Five findings for a credit manager

This report uses 673,314 finished, individual Lending Club loans, of which 99,742 (14.81%) went bad. "Bad" means the loan was charged off. See the [loan rules](loan_rules.md) for how the loans were chosen.

**How to read it**

- 36-month loans (issued 2007 to 2015) and 60-month loans (issued 2010 to 2013) are shown separately.
- Groups with fewer than 500 loans are marked "too small", and we draw no conclusions from them.
- "Linked to" does not mean "causes". This data only includes people Lending Club approved.
- A gap in "points" is one bad rate minus another. For example, 20% against 15% is 5 points.
- Every number comes from [sql/04_exploration.sql](../sql/04_exploration.sql). To repeat it, run `python src/run_sql.py sql/04_exploration.sql`.

## 1. Lending Club's grade works, but the same grade is riskier over 60 months

![Bad rate by grade and term](figures/bad_rate_by_grade.png)

**The numbers.** The bad rate rises at every step from A to G. On 36-month loans it goes from 5.48% (7,825 of 142,893 loans) to 39.96% (207 of 518). On 60-month loans it goes from 8.38% (101 of 1,205) to 36.53% (492 of 1,347).

A longer loan is linked to a higher bad rate inside the same grade. In 2013, when both lengths were sold, grade C loans went bad 15.30% of the time over 36 months (3,777 of 24,693) and 21.61% over 60 months (2,904 of 13,437). Across all years this holds from A to F, but not in G.

**What the lender could do.** Do not treat a grade as one level of risk. Set prices and limits by grade *and* loan length.

**Caution.** A 60-month loan has longer to go wrong, and people who choose it may be different. Grade G is also small on 36-month loans, with only 518.

## 2. Income tells the lender something the grade misses

![Bad rate by income band](figures/bad_rate_by_income.png)

**The numbers.** On 36-month loans, the bad rate is 20.49% for incomes under $30k (9,499 of 46,368) and 9.55% for $150k or more (3,301 of 34,572). On 60-month loans it falls from 31.40% (281 of 895) to 18.54% (560 of 3,021).

The pattern holds in every grade we could judge. Comparing incomes under $50k with $100k or more in the same grade, the average gap is 4.65 points over 36 months and 10.93 points over 60 months.

**What the lender could do.** Look at income as well as grade, above all for 60-month loans. For example, offer lower-income applicants a shorter term or a smaller amount, then test whether it helps.

**Caution.** Borrowers state their own income, and not all of it was checked. Income rules can also affect some groups of people more than others, so they need a fair-lending review.

## 3. From 2013 to 2015, 36-month loans got riskier while interest rates fell

![Bad rate by year](figures/bad_rate_by_year.png)

**The numbers.** The bad rate on 36-month loans rose from 12.33% in 2013 (12,378 of 100,422) to 14.88% in 2015 (42,089 of 282,787). Over the same years, the average interest rate fell from 13.37% to 11.27%.

The mix of grades does not explain this. If each grade had kept its 2013 bad rate, the 2015 mix would have given a bad rate of 11.77%, not 14.88%. Instead, the bad rate rose inside every grade from A to F. In grade C it went from 15.30% to 19.44% (15,039 of 77,348), while that grade's average rate fell from 15.39% to 13.24%.

**What the lender could do.** Track the bad rate for each grade and issue year, and review prices when a grade starts to drift.

**Caution.** Three years is a short trend, and the data cannot say why it happened. We cannot check 60-month loans after 2013, because too many had not finished.

## 4. High debt-to-income is linked to more bad loans, even within the same grade

**The numbers.** On 36-month loans, the bad rate rises from 10.75% when debt-to-income is under 10 (13,124 of 122,051) to 20.11% at 30 or more (9,791 of 48,682). On 60-month loans it rises from 20.61% (1,939 of 9,409) to 29.63% (806 of 2,720).

Comparing 25 or more with under 15 in the same grade, the average gap is 4.65 points over 36 months and 5.41 points over 60 months. It holds in every grade we could judge.

**What the lender could do.** Send applications with a debt-to-income of 25 or more for a closer look, starting with the weaker grades. In grade E over 36 months, the bad rate is 33.45% at 25 or more (2,078 of 6,213), against 24.45% under 15 (1,782 of 7,288).

**Caution.** Income is part of the debt-to-income sum, so findings 2 and 4 overlap. Do not add their gaps together.

## 5. Credit score matters, but the grade already covers most of it

**The numbers.** Credit score is the strongest single pattern we found. On 36-month loans, the bad rate is 18.25% for scores of 660 to 679 (39,739 of 217,689) and 5.81% for 740 or more (3,621 of 62,371). On 60-month loans it is 31.40% (4,485 of 14,282) and 15.16% (983 of 6,485).

Most of that gap disappears inside a grade. On 36-month loans, comparing 660 to 679 with 720 or more, the gap is 10.90 points overall, but only 3.29 points on average within the same grade.

**What the lender could do.** Avoid counting the score twice. Once the grade is known, income and debt-to-income had wider same-grade gaps than the score did.

**Caution.** Almost everyone here scored 660 or more, so this says nothing about lower scores. On 60-month loans, only 2 grades had enough loans to compare. The size of every gap also depends on where we split the groups.

## Also worth knowing

- **Small business loans** have the highest bad rate of any purpose: 22.37% over 36 months (1,656 of 7,402) and 36.56% over 60 months (450 of 1,231). On 36-month loans this holds in all 5 grades we could judge. The 60-month grades are too small to compare.
- **Renters** go bad more often than borrowers with a mortgage: 16.36% against 11.39% over 36 months, and 28.77% against 23.16% over 60 months. This holds in every grade we could judge.
- **Employment length** hardly matters once it is filled in. But when it is blank, the bad rate is 20.49% over 36 months (7,396 of 36,098) and 29.68% over 60 months (425 of 1,432). A blank may mean the person had no job, but the data does not say.

## Why we chose these bands

- **Income:** round numbers around the median, which is $60,000 for 36-month loans and $70,000 for 60-month loans. The bands are narrower where most borrowers are. Even the smallest group has 895 loans.
- **Debt-to-income:** steps of 5 from 10 to 30, with wider bands at each end. No loan here has a missing value.
- **Credit score:** steps of 20 points. Lending Club approved almost nobody below 660, so the 2 loans under that are shown but too small.

## All the results

### Question 1: grade

| Term | Grade | Total loans | Bad loans | Bad rate | Average interest rate | Note |
|---|---|---|---|---|---|---|
| 36 | A | 142,893 | 7,825 | 5.48% | 7.22% |  |
| 36 | B | 211,554 | 23,676 | 11.19% | 10.86% |  |
| 36 | C | 161,734 | 28,973 | 17.91% | 13.93% |  |
| 36 | D | 76,002 | 17,725 | 23.32% | 17.18% |  |
| 36 | E | 21,384 | 6,108 | 28.56% | 19.86% |  |
| 36 | F | 4,260 | 1,398 | 32.82% | 23.63% |  |
| 36 | G | 518 | 207 | 39.96% | 25.63% |  |
| 60 | A | 1,205 | 101 | 8.38% | 8.37% |  |
| 60 | B | 8,208 | 1,279 | 15.58% | 11.73% |  |
| 60 | C | 17,772 | 3,861 | 21.73% | 15.50% |  |
| 60 | D | 10,390 | 2,835 | 27.29% | 18.25% |  |
| 60 | E | 10,208 | 3,182 | 31.17% | 20.92% |  |
| 60 | F | 5,839 | 2,080 | 35.62% | 23.23% |  |
| 60 | G | 1,347 | 492 | 36.53% | 24.57% |  |

### Question 2: purpose

| Term | Purpose | Total loans | Bad loans | Bad rate | Note |
|---|---|---|---|---|---|
| 36 | Small business | 7,402 | 1,656 | 22.37% |  |
| 36 | Renewable energy | 470 | 93 | 19.79% | too small |
| 36 | Moving | 4,622 | 881 | 19.06% |  |
| 36 | House | 2,576 | 451 | 17.51% |  |
| 36 | Medical | 6,908 | 1,172 | 16.97% |  |
| 36 | Other | 33,691 | 5,422 | 16.09% |  |
| 36 | Educational | 310 | 49 | 15.81% | too small |
| 36 | Vacation | 4,311 | 672 | 15.59% |  |
| 36 | Debt consolidation | 350,669 | 51,097 | 14.57% |  |
| 36 | Major purchase | 12,922 | 1,603 | 12.41% |  |
| 36 | Home improvement | 35,632 | 4,409 | 12.37% |  |
| 36 | Credit card | 150,027 | 17,410 | 11.60% |  |
| 36 | Car | 6,902 | 788 | 11.42% |  |
| 36 | Wedding | 1,903 | 209 | 10.98% |  |
| 60 | Educational | 16 | 7 | 43.75% | too small |
| 60 | Small business | 1,231 | 450 | 36.56% |  |
| 60 | Vacation | 114 | 32 | 28.07% | too small |
| 60 | Other | 2,667 | 737 | 27.63% |  |
| 60 | Debt consolidation | 35,115 | 9,162 | 26.09% |  |
| 60 | House | 414 | 100 | 24.15% | too small |
| 60 | Medical | 335 | 80 | 23.88% | too small |
| 60 | Renewable energy | 42 | 10 | 23.81% | too small |
| 60 | Moving | 193 | 45 | 23.32% | too small |
| 60 | Credit card | 8,971 | 2,054 | 22.90% |  |
| 60 | Major purchase | 1,152 | 243 | 21.09% |  |
| 60 | Home improvement | 3,448 | 707 | 20.50% |  |
| 60 | Wedding | 387 | 69 | 17.83% | too small |
| 60 | Car | 884 | 134 | 15.16% |  |

![Bad rate by purpose](figures/bad_rate_by_purpose.png)

### Question 3: income

| Term | Income | Total loans | Bad loans | Bad rate | Note |
|---|---|---|---|---|---|
| 36 | Under $30k | 46,368 | 9,499 | 20.49% |  |
| 36 | $30k to $50k | 159,997 | 26,815 | 16.76% |  |
| 36 | $50k to $75k | 189,941 | 26,065 | 13.72% |  |
| 36 | $75k to $100k | 108,261 | 12,436 | 11.49% |  |
| 36 | $100k to $150k | 79,206 | 7,796 | 9.84% |  |
| 36 | $150k or more | 34,572 | 3,301 | 9.55% |  |
| 60 | Under $30k | 895 | 281 | 31.40% |  |
| 60 | $30k to $50k | 10,294 | 3,074 | 29.86% |  |
| 60 | $50k to $75k | 19,775 | 5,316 | 26.88% |  |
| 60 | $75k to $100k | 12,467 | 2,860 | 22.94% |  |
| 60 | $100k to $150k | 8,517 | 1,739 | 20.42% |  |
| 60 | $150k or more | 3,021 | 560 | 18.54% |  |

### Question 4: debt-to-income

| Term | Debt-to-income | Total loans | Bad loans | Bad rate | Note |
|---|---|---|---|---|---|
| 36 | Under 10 | 122,051 | 13,124 | 10.75% |  |
| 36 | 10 to 15 | 130,995 | 15,292 | 11.67% |  |
| 36 | 15 to 20 | 134,398 | 18,113 | 13.48% |  |
| 36 | 20 to 25 | 109,334 | 16,796 | 15.36% |  |
| 36 | 25 to 30 | 72,885 | 12,796 | 17.56% |  |
| 36 | 30 or more | 48,682 | 9,791 | 20.11% |  |
| 60 | Under 10 | 9,409 | 1,939 | 20.61% |  |
| 60 | 10 to 15 | 11,734 | 2,741 | 23.36% |  |
| 60 | 15 to 20 | 13,498 | 3,397 | 25.17% |  |
| 60 | 20 to 25 | 11,352 | 3,142 | 27.68% |  |
| 60 | 25 to 30 | 6,256 | 1,805 | 28.85% |  |
| 60 | 30 or more | 2,720 | 806 | 29.63% |  |

Missing debt-to-income: 0 loans for both terms.

### Question 5: credit score at application

| Term | Credit score | Total loans | Bad loans | Bad rate | Note |
|---|---|---|---|---|---|
| 36 | Under 660 | 2 | 0 | 0.00% | too small |
| 36 | 660 to 679 | 217,689 | 39,739 | 18.25% |  |
| 36 | 680 to 699 | 168,648 | 24,983 | 14.81% |  |
| 36 | 700 to 719 | 111,225 | 12,540 | 11.27% |  |
| 36 | 720 to 739 | 58,410 | 5,029 | 8.61% |  |
| 36 | 740 or more | 62,371 | 3,621 | 5.81% |  |
| 60 | 660 to 679 | 14,282 | 4,485 | 31.40% |  |
| 60 | 680 to 699 | 15,769 | 4,320 | 27.40% |  |
| 60 | 700 to 719 | 11,606 | 2,682 | 23.11% |  |
| 60 | 720 to 739 | 6,827 | 1,360 | 19.92% |  |
| 60 | 740 or more | 6,485 | 983 | 15.16% |  |

### Question 6: home ownership and employment length

| Term | Home ownership | Total loans | Bad loans | Bad rate | Note |
|---|---|---|---|---|---|
| 36 | OTHER | 137 | 24 | 17.52% | too small |
| 36 | RENT | 268,187 | 43,868 | 16.36% |  |
| 36 | NONE | 38 | 6 | 15.79% | too small |
| 36 | OWN | 62,861 | 9,315 | 14.82% |  |
| 36 | MORTGAGE | 287,120 | 32,699 | 11.39% |  |
| 36 | ANY | 2 | 0 | 0.00% | too small |
| 60 | OTHER | 7 | 3 | 42.86% | too small |
| 60 | RENT | 17,502 | 5,036 | 28.77% |  |
| 60 | OWN | 3,928 | 1,027 | 26.15% |  |
| 60 | MORTGAGE | 33,525 | 7,763 | 23.16% |  |
| 60 | NONE | 7 | 1 | 14.29% | too small |

| Term | Employment length | Total loans | Bad loans | Bad rate | Note |
|---|---|---|---|---|---|
| 36 | Under 1 year | 51,444 | 7,430 | 14.44% |  |
| 36 | 1 year | 41,666 | 5,966 | 14.32% |  |
| 36 | 2 years | 56,844 | 7,856 | 13.82% |  |
| 36 | 3 years | 50,424 | 6,991 | 13.86% |  |
| 36 | 4 years | 37,573 | 5,191 | 13.82% |  |
| 36 | 5 years | 39,472 | 5,416 | 13.72% |  |
| 36 | 6 years | 30,175 | 4,142 | 13.73% |  |
| 36 | 7 years | 30,796 | 4,211 | 13.67% |  |
| 36 | 8 years | 30,211 | 4,217 | 13.96% |  |
| 36 | 9 years | 23,361 | 3,223 | 13.80% |  |
| 36 | 10+ years | 190,281 | 23,873 | 12.55% |  |
| 36 | Missing | 36,098 | 7,396 | 20.49% |  |
| 60 | Under 1 year | 3,472 | 917 | 26.41% |  |
| 60 | 1 year | 2,806 | 714 | 25.45% |  |
| 60 | 2 years | 4,228 | 1,022 | 24.17% |  |
| 60 | 3 years | 3,825 | 947 | 24.76% |  |
| 60 | 4 years | 3,115 | 791 | 25.39% |  |
| 60 | 5 years | 4,106 | 1,017 | 24.77% |  |
| 60 | 6 years | 3,351 | 863 | 25.75% |  |
| 60 | 7 years | 3,283 | 840 | 25.59% |  |
| 60 | 8 years | 2,610 | 671 | 25.71% |  |
| 60 | 9 years | 2,197 | 587 | 26.72% |  |
| 60 | 10+ years | 20,544 | 5,036 | 24.51% |  |
| 60 | Missing | 1,432 | 425 | 29.68% |  |

### Question 7: states

Only states with at least 1,000 loans in that term are ranked: 46 for 36-month loans and 17 for 60-month loans. With only 17 states, AZ, CA and OH appear in both 60-month lists, so those lists mostly show the full ranking. Nearby positions are close together, so do not read much into the exact order.

**10 highest**

| Term | Position | State | Total loans | Bad loans | Bad rate |
|---|---|---|---|---|---|
| 36 | 1 | MS | 2,491 | 464 | 18.63% |
| 36 | 2 | NV | 9,163 | 1,593 | 17.39% |
| 36 | 3 | AR | 4,548 | 773 | 17.00% |
| 36 | 4 | OK | 5,472 | 917 | 16.76% |
| 36 | 5 | AL | 7,292 | 1,186 | 16.26% |
| 36 | 6 | TN | 8,453 | 1,357 | 16.05% |
| 36 | 7 | SD | 1,279 | 198 | 15.48% |
| 36 | 8 | FL | 43,812 | 6,780 | 15.48% |
| 36 | 9 | LA | 7,113 | 1,096 | 15.41% |
| 36 | 10 | NY | 52,989 | 8,003 | 15.10% |
| 60 | 1 | NY | 4,541 | 1,273 | 28.03% |
| 60 | 2 | FL | 3,420 | 940 | 27.49% |
| 60 | 3 | NC | 1,738 | 473 | 27.22% |
| 60 | 4 | NJ | 2,331 | 625 | 26.81% |
| 60 | 5 | PA | 2,126 | 568 | 26.72% |
| 60 | 6 | MD | 1,509 | 393 | 26.04% |
| 60 | 7 | MI | 1,328 | 345 | 25.98% |
| 60 | 8 | OH | 1,922 | 499 | 25.96% |
| 60 | 9 | AZ | 1,196 | 304 | 25.42% |
| 60 | 10 | CA | 7,668 | 1,895 | 24.71% |

**10 lowest**

| Term | Position | State | Total loans | Bad loans | Bad rate |
|---|---|---|---|---|---|
| 36 | 1 | NH | 2,949 | 271 | 9.19% |
| 36 | 2 | DC | 1,822 | 173 | 9.50% |
| 36 | 3 | VT | 1,237 | 124 | 10.02% |
| 36 | 4 | WV | 2,746 | 285 | 10.38% |
| 36 | 5 | KS | 5,349 | 585 | 10.94% |
| 36 | 6 | WY | 1,368 | 150 | 10.96% |
| 36 | 7 | OR | 7,886 | 881 | 11.17% |
| 36 | 8 | SC | 7,033 | 794 | 11.29% |
| 36 | 9 | CO | 12,946 | 1,466 | 11.32% |
| 36 | 10 | WA | 13,690 | 1,564 | 11.42% |
| 60 | 1 | CO | 1,156 | 229 | 19.81% |
| 60 | 2 | IL | 2,106 | 486 | 23.08% |
| 60 | 3 | MA | 1,423 | 330 | 23.19% |
| 60 | 4 | WA | 1,239 | 292 | 23.57% |
| 60 | 5 | TX | 4,089 | 968 | 23.67% |
| 60 | 6 | GA | 1,869 | 448 | 23.97% |
| 60 | 7 | VA | 1,980 | 479 | 24.19% |
| 60 | 8 | CA | 7,668 | 1,895 | 24.71% |
| 60 | 9 | AZ | 1,196 | 304 | 25.42% |
| 60 | 10 | OH | 1,922 | 499 | 25.96% |

### Question 8: year

| Term | Year | Total loans | Bad loans | Bad rate | Average interest rate | Note |
|---|---|---|---|---|---|---|
| 36 | 2007 | 251 | 45 | 17.93% | 10.32% | too small |
| 36 | 2008 | 1,562 | 247 | 15.81% | 11.16% |  |
| 36 | 2009 | 4,716 | 594 | 12.60% | 12.19% |  |
| 36 | 2010 | 8,466 | 842 | 9.95% | 11.09% |  |
| 36 | 2011 | 14,101 | 1,499 | 10.63% | 10.55% |  |
| 36 | 2012 | 43,470 | 5,903 | 13.58% | 12.63% |  |
| 36 | 2013 | 100,422 | 12,378 | 12.33% | 13.37% |  |
| 36 | 2014 | 162,570 | 22,315 | 13.73% | 12.47% |  |
| 36 | 2015 | 282,787 | 42,089 | 14.88% | 11.27% |  |
| 60 | 2010 | 3,070 | 645 | 21.01% | 13.57% |  |
| 60 | 2011 | 7,620 | 1,798 | 23.60% | 15.31% |  |
| 60 | 2012 | 9,897 | 2,741 | 27.70% | 18.08% |  |
| 60 | 2013 | 34,382 | 8,646 | 25.15% | 17.93% |  |

**Percent of each year's loans in each grade**

| Term | Year | Total loans | A | B | C | D | E to G |
|---|---|---|---|---|---|---|---|
| 36 | 2007 | 251 | 22.7% | 24.3% | 29.9% | 14.7% | 8.4% |
| 36 | 2008 | 1,562 | 18.9% | 32.5% | 28.0% | 14.2% | 6.4% |
| 36 | 2009 | 4,716 | 25.0% | 28.9% | 25.3% | 13.9% | 6.8% |
| 36 | 2010 | 8,466 | 30.0% | 31.6% | 21.7% | 12.4% | 4.2% |
| 36 | 2011 | 14,101 | 39.6% | 33.5% | 15.6% | 8.9% | 2.4% |
| 36 | 2012 | 43,470 | 24.7% | 38.7% | 22.8% | 11.7% | 2.1% |
| 36 | 2013 | 100,422 | 17.0% | 40.1% | 24.6% | 14.4% | 3.8% |
| 36 | 2014 | 162,570 | 21.7% | 32.9% | 27.1% | 12.6% | 5.7% |
| 36 | 2015 | 282,787 | 24.8% | 32.4% | 27.4% | 11.6% | 3.9% |
| 60 | 2010 | 3,070 | 8.5% | 28.0% | 20.3% | 18.2% | 25.0% |
| 60 | 2011 | 7,620 | 2.3% | 24.2% | 22.8% | 20.1% | 30.6% |
| 60 | 2012 | 9,897 | 1.5% | 17.2% | 19.9% | 22.6% | 38.8% |
| 60 | 2013 | 34,382 | 1.8% | 11.1% | 39.1% | 17.6% | 30.4% |

**Does the grade mix explain the rise on 36-month loans?** The expected rate uses the 2015 mix with 2013 bad rates.

| Actual 2013 | Expected 2015 | Actual 2015 |
|---|---|---|
| 12.33% | 11.77% | 14.88% |

**Bad rate by year within each grade**

<details>
<summary>Show the table</summary>

| Term | Grade | Year | Total loans | Bad loans | Bad rate | Average interest rate | Note |
|---|---|---|---|---|---|---|---|
| 36 | A | 2012 | 10,753 | 778 | 7.24% | 7.60% |  |
| 36 | A | 2013 | 17,057 | 778 | 4.56% | 7.70% |  |
| 36 | A | 2014 | 35,333 | 1,902 | 5.38% | 7.45% |  |
| 36 | A | 2015 | 70,100 | 3,802 | 5.42% | 6.90% |  |
| 36 | B | 2012 | 16,805 | 2,112 | 12.57% | 12.13% |  |
| 36 | B | 2013 | 40,313 | 3,945 | 9.79% | 11.80% |  |
| 36 | B | 2014 | 53,460 | 5,733 | 10.72% | 11.19% |  |
| 36 | B | 2015 | 91,645 | 10,901 | 11.89% | 10.02% |  |
| 36 | C | 2012 | 9,902 | 1,740 | 17.57% | 15.24% |  |
| 36 | C | 2013 | 24,693 | 3,777 | 15.30% | 15.39% |  |
| 36 | C | 2014 | 44,042 | 7,573 | 17.19% | 14.07% |  |
| 36 | C | 2015 | 77,348 | 15,039 | 19.44% | 13.24% |  |
| 36 | D | 2012 | 5,088 | 1,076 | 21.15% | 18.25% |  |
| 36 | D | 2013 | 14,505 | 2,958 | 20.39% | 18.66% |  |
| 36 | D | 2014 | 20,510 | 4,548 | 22.17% | 17.03% |  |
| 36 | D | 2015 | 32,668 | 8,563 | 26.21% | 16.64% |  |
| 36 | E | 2012 | 795 | 174 | 21.89% | 20.84% |  |
| 36 | E | 2013 | 3,231 | 753 | 23.31% | 21.57% |  |
| 36 | E | 2014 | 7,066 | 1,910 | 27.03% | 20.32% |  |
| 36 | E | 2015 | 9,424 | 3,095 | 32.84% | 19.11% |  |
| 36 | F | 2012 | 103 | 19 | 18.45% | 22.92% | too small |
| 36 | F | 2013 | 608 | 163 | 26.81% | 23.92% |  |
| 36 | F | 2014 | 1,980 | 584 | 29.49% | 24.18% |  |
| 36 | F | 2015 | 1,358 | 576 | 42.42% | 23.54% |  |
| 36 | G | 2012 | 24 | 4 | 16.67% | 24.62% | too small |
| 36 | G | 2013 | 15 | 4 | 26.67% | 25.75% | too small |
| 36 | G | 2014 | 179 | 65 | 36.31% | 25.73% | too small |
| 36 | G | 2015 | 244 | 113 | 46.31% | 26.86% | too small |
| 60 | A | 2012 | 148 | 11 | 7.43% | 8.44% | too small |
| 60 | A | 2013 | 622 | 53 | 8.52% | 8.97% |  |
| 60 | B | 2012 | 1,702 | 288 | 16.92% | 12.31% |  |
| 60 | B | 2013 | 3,802 | 543 | 14.28% | 11.92% |  |
| 60 | C | 2012 | 1,973 | 445 | 22.55% | 15.42% |  |
| 60 | C | 2013 | 13,437 | 2,904 | 21.61% | 15.83% |  |
| 60 | D | 2012 | 2,235 | 643 | 28.77% | 18.80% |  |
| 60 | D | 2013 | 6,061 | 1,642 | 27.09% | 18.73% |  |
| 60 | E | 2012 | 2,390 | 804 | 33.64% | 21.13% |  |
| 60 | E | 2013 | 5,828 | 1,829 | 31.38% | 21.81% |  |
| 60 | F | 2012 | 1,212 | 446 | 36.80% | 23.11% |  |
| 60 | F | 2013 | 3,784 | 1,367 | 36.13% | 23.99% |  |
| 60 | G | 2012 | 237 | 104 | 43.88% | 24.48% | too small |
| 60 | G | 2013 | 848 | 308 | 36.32% | 25.50% |  |

</details>

### Question 9: do the patterns hold within the same grade?

**How we picked the three strongest patterns.** Strength is the average distance between each group's bad rate and the overall rate for that term, in points. Bigger groups count for more, so a tiny unusual group cannot win.

| Pattern | Strength (points) |
|---|---|
| Credit score | 4.05 |
| Income | 2.83 |
| Home ownership | 2.38 |
| Debt-to-income | 2.34 |
| Purpose | 1.67 |
| Employment length | 0.83 |

The top three are credit score, income and home ownership. We also tested debt-to-income, because it almost ties with home ownership, and small business loans, because they are the riskiest purpose.

**Summary.** "Gap ignoring grade" compares the two groups directly. "Same-grade gap" compares them inside each grade, then averages. Both use only grades with at least 500 loans on each side.

| Pattern | Term | Grades judged | Grades where it holds | Total loans | Bad loans | Riskier: bad rate | Safer: bad rate | Gap ignoring grade | Same-grade gap |
|---|---|---|---|---|---|---|---|---|---|
| Credit score: 660-679 vs 720+ | 36 | 5 | 5 | 335,092 | 47,254 | 18.03% | 7.12% | 10.90 | 3.29 |
| Credit score: 660-679 vs 720+ | 60 | 2 | 2 | 10,717 | 2,529 | 25.95% | 21.25% | 4.70 | 3.23 |
| Extra: debt-to-income 25+ vs under 15 | 36 | 6 | 6 | 374,279 | 50,868 | 18.54% | 11.21% | 7.33 | 4.65 |
| Extra: debt-to-income 25+ vs under 15 | 60 | 5 | 5 | 28,611 | 6,976 | 29.05% | 22.35% | 6.70 | 5.41 |
| Extra: small business vs other purposes | 36 | 5 | 5 | 613,567 | 84,307 | 21.58% | 13.65% | 7.93 | 4.38 |
| Home: rent vs mortgage | 36 | 6 | 6 | 554,853 | 76,384 | 16.33% | 11.37% | 4.96 | 3.18 |
| Home: rent vs mortgage | 60 | 6 | 6 | 49,910 | 12,706 | 28.92% | 23.62% | 5.30 | 3.31 |
| Income: under $50k vs $100k+ | 36 | 5 | 5 | 317,023 | 46,334 | 17.37% | 9.67% | 7.70 | 4.65 |
| Income: under $50k vs $100k+ | 60 | 5 | 5 | 21,569 | 5,416 | 30.32% | 19.91% | 10.41 | 10.93 |

**Every grade**

<details>
<summary>Show the table</summary>

| Pattern | Term | Grade | Riskier: loans | Riskier: bad | Riskier: bad rate | Safer: loans | Safer: bad | Safer: bad rate | Gap (points) | Note |
|---|---|---|---|---|---|---|---|---|---|---|
| Credit score: 660-679 vs 720+ | 36 | A | 10,755 | 847 | 7.88% | 75,357 | 3,360 | 4.46% | 3.42 |  |
| Credit score: 660-679 vs 720+ | 36 | B | 66,567 | 8,172 | 12.28% | 31,142 | 2,795 | 8.98% | 3.30 |  |
| Credit score: 660-679 vs 720+ | 36 | C | 79,024 | 14,986 | 18.96% | 10,202 | 1,552 | 15.21% | 3.75 |  |
| Credit score: 660-679 vs 720+ | 36 | D | 44,683 | 10,759 | 24.08% | 3,148 | 665 | 21.12% | 2.95 |  |
| Credit score: 660-679 vs 720+ | 36 | E | 13,428 | 3,896 | 29.01% | 786 | 222 | 28.24% | 0.77 |  |
| Credit score: 660-679 vs 720+ | 36 | F | 2,879 | 937 | 32.55% | 131 | 52 | 39.69% | -7.15 | too small |
| Credit score: 660-679 vs 720+ | 36 | G | 353 | 142 | 40.23% | 15 | 4 | 26.67% | 13.56 | too small |
| Credit score: 660-679 vs 720+ | 60 | A | 0 |  |  | 1,160 | 95 | 8.19% |  | too small |
| Credit score: 660-679 vs 720+ | 60 | B | 73 | 9 | 12.33% | 6,173 | 928 | 15.03% | -2.70 | too small |
| Credit score: 660-679 vs 720+ | 60 | C | 2,858 | 653 | 22.85% | 4,318 | 882 | 20.43% | 2.42 |  |
| Credit score: 660-679 vs 720+ | 60 | D | 2,490 | 735 | 29.52% | 1,051 | 259 | 24.64% | 4.87 |  |
| Credit score: 660-679 vs 720+ | 60 | E | 4,409 | 1,450 | 32.89% | 450 | 131 | 29.11% | 3.78 | too small |
| Credit score: 660-679 vs 720+ | 60 | F | 3,494 | 1,287 | 36.83% | 133 | 40 | 30.08% | 6.76 | too small |
| Credit score: 660-679 vs 720+ | 60 | G | 958 | 351 | 36.64% | 27 | 8 | 29.63% | 7.01 | too small |
| Extra: debt-to-income 25+ vs under 15 | 36 | A | 17,183 | 1,293 | 7.52% | 70,921 | 3,264 | 4.60% | 2.92 |  |
| Extra: debt-to-income 25+ vs under 15 | 36 | B | 37,772 | 5,097 | 13.49% | 88,423 | 8,603 | 9.73% | 3.76 |  |
| Extra: debt-to-income 25+ vs under 15 | 36 | C | 38,776 | 8,159 | 21.04% | 58,471 | 8,967 | 15.34% | 5.71 |  |
| Extra: debt-to-income 25+ vs under 15 | 36 | D | 20,319 | 5,439 | 26.77% | 26,229 | 5,309 | 20.24% | 6.53 |  |
| Extra: debt-to-income 25+ vs under 15 | 36 | E | 6,213 | 2,078 | 33.45% | 7,288 | 1,782 | 24.45% | 8.99 |  |
| Extra: debt-to-income 25+ vs under 15 | 36 | F | 1,139 | 442 | 38.81% | 1,545 | 435 | 28.16% | 10.65 |  |
| Extra: debt-to-income 25+ vs under 15 | 36 | G | 165 | 79 | 47.88% | 169 | 56 | 33.14% | 14.74 | too small |
| Extra: debt-to-income 25+ vs under 15 | 60 | A | 78 | 7 | 8.97% | 705 | 54 | 7.66% | 1.31 | too small |
| Extra: debt-to-income 25+ vs under 15 | 60 | B | 947 | 179 | 18.90% | 3,943 | 572 | 14.51% | 4.40 |  |
| Extra: debt-to-income 25+ vs under 15 | 60 | C | 2,915 | 714 | 24.49% | 6,668 | 1,274 | 19.11% | 5.39 |  |
| Extra: debt-to-income 25+ vs under 15 | 60 | D | 1,937 | 564 | 29.12% | 3,718 | 955 | 25.69% | 3.43 |  |
| Extra: debt-to-income 25+ vs under 15 | 60 | E | 1,779 | 617 | 34.68% | 3,590 | 993 | 27.66% | 7.02 |  |
| Extra: debt-to-income 25+ vs under 15 | 60 | F | 1,096 | 446 | 40.69% | 2,018 | 662 | 32.80% | 7.89 |  |
| Extra: debt-to-income 25+ vs under 15 | 60 | G | 224 | 84 | 37.50% | 501 | 170 | 33.93% | 3.57 | too small |
| Extra: small business vs other purposes | 36 | A | 824 | 100 | 12.14% | 142,069 | 7,725 | 5.44% | 6.70 |  |
| Extra: small business vs other purposes | 36 | B | 1,228 | 213 | 17.35% | 210,326 | 23,463 | 11.16% | 6.19 |  |
| Extra: small business vs other purposes | 36 | C | 1,927 | 368 | 19.10% | 159,807 | 28,605 | 17.90% | 1.20 |  |
| Extra: small business vs other purposes | 36 | D | 1,975 | 498 | 25.22% | 74,027 | 17,227 | 23.27% | 1.94 |  |
| Extra: small business vs other purposes | 36 | E | 1,016 | 325 | 31.99% | 20,368 | 5,783 | 28.39% | 3.60 |  |
| Extra: small business vs other purposes | 36 | F | 345 | 116 | 33.62% | 3,915 | 1,282 | 32.75% | 0.88 | too small |
| Extra: small business vs other purposes | 36 | G | 87 | 36 | 41.38% | 431 | 171 | 39.68% | 1.70 | too small |
| Extra: small business vs other purposes | 60 | A | 13 | 3 | 23.08% | 1,192 | 98 | 8.22% | 14.86 | too small |
| Extra: small business vs other purposes | 60 | B | 206 | 60 | 29.13% | 8,002 | 1,219 | 15.23% | 13.89 | too small |
| Extra: small business vs other purposes | 60 | C | 211 | 77 | 36.49% | 17,561 | 3,784 | 21.55% | 14.95 | too small |
| Extra: small business vs other purposes | 60 | D | 193 | 68 | 35.23% | 10,197 | 2,767 | 27.14% | 8.10 | too small |
| Extra: small business vs other purposes | 60 | E | 258 | 91 | 35.27% | 9,950 | 3,091 | 31.07% | 4.21 | too small |
| Extra: small business vs other purposes | 60 | F | 246 | 104 | 42.28% | 5,593 | 1,976 | 35.33% | 6.95 | too small |
| Extra: small business vs other purposes | 60 | G | 104 | 47 | 45.19% | 1,243 | 445 | 35.80% | 9.39 | too small |
| Home: rent vs mortgage | 36 | A | 47,873 | 3,162 | 6.60% | 81,001 | 3,808 | 4.70% | 1.90 |  |
| Home: rent vs mortgage | 36 | B | 90,316 | 11,424 | 12.65% | 100,601 | 9,776 | 9.72% | 2.93 |  |
| Home: rent vs mortgage | 36 | C | 77,657 | 15,270 | 19.66% | 67,151 | 10,563 | 15.73% | 3.93 |  |
| Home: rent vs mortgage | 36 | D | 38,361 | 9,655 | 25.17% | 29,290 | 6,127 | 20.92% | 4.25 |  |
| Home: rent vs mortgage | 36 | E | 11,297 | 3,434 | 30.40% | 7,590 | 1,966 | 25.90% | 4.49 |  |
| Home: rent vs mortgage | 36 | F | 2,415 | 813 | 33.66% | 1,301 | 386 | 29.67% | 4.00 |  |
| Home: rent vs mortgage | 36 | G | 268 | 110 | 41.04% | 186 | 73 | 39.25% | 1.80 | too small |
| Home: rent vs mortgage | 60 | A | 179 | 26 | 14.53% | 938 | 67 | 7.14% | 7.38 | too small |
| Home: rent vs mortgage | 60 | B | 1,857 | 344 | 18.52% | 5,746 | 831 | 14.46% | 4.06 |  |
| Home: rent vs mortgage | 60 | C | 4,913 | 1,161 | 23.63% | 11,688 | 2,430 | 20.79% | 2.84 |  |
| Home: rent vs mortgage | 60 | D | 3,549 | 1,011 | 28.49% | 6,096 | 1,616 | 26.51% | 1.98 |  |
| Home: rent vs mortgage | 60 | E | 3,902 | 1,312 | 33.62% | 5,546 | 1,641 | 29.59% | 4.03 |  |
| Home: rent vs mortgage | 60 | F | 2,527 | 955 | 37.79% | 2,861 | 961 | 33.59% | 4.20 |  |
| Home: rent vs mortgage | 60 | G | 575 | 227 | 39.48% | 650 | 217 | 33.38% | 6.09 |  |
| Income: under $50k vs $100k+ | 36 | A | 28,909 | 2,188 | 7.57% | 40,247 | 1,708 | 4.24% | 3.32 |  |
| Income: under $50k vs $100k+ | 36 | B | 66,820 | 8,855 | 13.25% | 37,622 | 3,352 | 8.91% | 4.34 |  |
| Income: under $50k vs $100k+ | 36 | C | 64,241 | 12,864 | 20.02% | 23,026 | 3,355 | 14.57% | 5.45 |  |
| Income: under $50k vs $100k+ | 36 | D | 33,446 | 8,399 | 25.11% | 9,716 | 1,889 | 19.44% | 5.67 |  |
| Income: under $50k vs $100k+ | 36 | E | 10,342 | 3,079 | 29.77% | 2,654 | 645 | 24.30% | 5.47 |  |
| Income: under $50k vs $100k+ | 36 | F | 2,329 | 814 | 34.95% | 437 | 125 | 28.60% | 6.35 | too small |
| Income: under $50k vs $100k+ | 36 | G | 278 | 115 | 41.37% | 76 | 23 | 30.26% | 11.10 | too small |
| Income: under $50k vs $100k+ | 60 | A | 258 | 29 | 11.24% | 291 | 17 | 5.84% | 5.40 | too small |
| Income: under $50k vs $100k+ | 60 | B | 1,629 | 355 | 21.79% | 1,822 | 221 | 12.13% | 9.66 |  |
| Income: under $50k vs $100k+ | 60 | C | 3,899 | 1,050 | 26.93% | 3,276 | 504 | 15.38% | 11.55 |  |
| Income: under $50k vs $100k+ | 60 | D | 2,213 | 713 | 32.22% | 2,037 | 454 | 22.29% | 9.93 |  |
| Income: under $50k vs $100k+ | 60 | E | 2,053 | 736 | 35.85% | 2,345 | 596 | 25.42% | 10.43 |  |
| Income: under $50k vs $100k+ | 60 | F | 974 | 411 | 42.20% | 1,321 | 376 | 28.46% | 13.73 |  |
| Income: under $50k vs $100k+ | 60 | G | 163 | 61 | 37.42% | 446 | 131 | 29.37% | 8.05 | too small |

</details>
