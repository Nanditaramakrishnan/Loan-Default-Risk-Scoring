"""Every choice that affects the model results, in one place."""

# --- Which loans ---------------------------------------------------------
TERM = 36
TRAIN_YEARS = (2007, 2013)  # first and last issue year
VALIDATION_YEAR = 2014
TEST_YEAR = 2015
SEED = 42

# --- Which features ------------------------------------------------------
# All are group A in reports/column_guide.md: known when the person applied.
# Direction: +1 = a higher value should mean MORE risk, -1 = LESS risk.
# The scorecard's bins must follow these directions.
# Step: bin edges are rounded up to a multiple of this, so they are easy to read.
NUMBER_FEATURES = {
    #  name                      (direction, step)
    "loan_amnt":                  (+1, 500),
    "annual_inc":                 (-1, 1000),
    "loan_to_income":             (+1, 0.01),  # loan_amnt / annual_inc
    "dti":                        (+1, 1),
    "fico_range_low":             (-1, 5),
    "emp_years":                  (-1, 1),     # emp_length as a number, 10 = 10+
    "delinq_2yrs":                (+1, 1),
    "mths_since_last_delinq":     (-1, 1),
    "mths_since_last_record":     (-1, 1),
    "inq_last_6mths":             (+1, 1),
    "open_acc":                   (+1, 1),
    "total_acc":                  (-1, 1),
    "pub_rec":                    (+1, 1),
    "revol_bal":                  (+1, 500),
    "revol_util":                 (+1, 1),
    "collections_12_mths_ex_med": (+1, 1),
    "acc_now_delinq":             (+1, 1),
    "chargeoff_within_12_mths":   (+1, 1),
    "delinq_amnt":                (+1, 1),
    "tax_liens":                  (+1, 1),
}
CATEGORY_FEATURES = ["home_ownership", "purpose"]

# --- Scorecard -----------------------------------------------------------
MAX_BINS = 5              # most bins per feature, not counting "missing"
MIN_BIN_SHARE = 0.05      # a number bin needs at least 5% of training loans
MIN_CATEGORY_SHARE = 0.01 # a category group needs at least 1%
MIN_LOANS = 500           # smaller groups get neutral points
MIN_FEATURES = 8
MAX_FEATURES = 12
MIN_GAIN = 0.0005         # after 8 features, stop when validation AUC gains less

# Points scale: 600 points = 10 good loans per bad loan.
# Every 20 points more doubles those odds. Higher = safer.
BASE_POINTS = 600
BASE_ODDS = 10
POINTS_TO_DOUBLE_ODDS = 20

# --- Challenger: settings tried on the validation year -------------------
LEAF_CHOICES = [7, 15, 31]
MIN_LEAF_CHOICES = [200, 1000]
LEARNING_RATE = 0.05
MAX_TREES = 400
TREE_STEP = 25            # check the validation AUC every 25 trees

# --- Measuring -----------------------------------------------------------
BOOTSTRAP_ROUNDS = 1000
LEAK_LIMIT = 0.80         # a ROC-AUC above this means: stop and look for leaks

# --- Stage 2: the approval line -------------------------------------------
# Everything here is chosen on the validation year (2014), never on 2015.
# ASSUMPTION: the yearly cost of the money still lent out. Not from the data.
COST_RATES = [0.03, 0.05, 0.07]
MAIN_COST_RATE = 0.05
LINE_START = 520          # nobody in 2014 scores below 520, so this approves everyone
LINE_END = 640
LINE_STEP = 5
APPROVAL_LINE = 570       # suggested: approve this many scorecard points or more

# --- Stage 2: the review group ---------------------------------------------
# Below the first score: decline. From the first score up to (not including) the
# second: a person reviews the file. From the second score up: approve.
WORKING_DAYS = 250                 # ASSUMPTION: working days in a year
FILES_PER_DAY = 50                 # ASSUMPTION: files the team can review in a day
REVIEW_GROUPS = {25: (566, 570), 50: (560, 570), 100: (560, 575)}  # files a day: scores
REVIEW_OPTIONS = [(565, 570), (570, 575), (560, 570), (565, 572), (565, 575), (560, 575), (565, 580), (560, 580)]
REVIEW_COSTS = [25, 50, 100]       # ASSUMPTION: dollars per file
MAIN_REVIEW_COST = 50
WRONG_DECLINES = [0.0, 0.10]       # ASSUMPTION: share of good loans reviewers wrongly decline

# MADE-UP applicants, to show how a decision is made. They are not real people.
MADE_UP_APPLICANTS = {
    "Applicant A": {"fico_range_low": 720, "annual_inc": 70000, "dti": 15, "inq_last_6mths": 0, "loan_amnt": 10000,
                    "purpose": "credit_card", "home_ownership": "MORTGAGE", "emp_years": 10, "total_acc": 22},
    "Applicant B": {"fico_range_low": 680, "annual_inc": 45000, "dti": 20, "inq_last_6mths": 2, "loan_amnt": 14000,
                    "purpose": "debt_consolidation", "home_ownership": "RENT", "emp_years": 5, "total_acc": 16},
    "Applicant C": {"fico_range_low": 670, "annual_inc": 40000, "dti": 22, "inq_last_6mths": 2, "loan_amnt": 12000,
                    "purpose": "debt_consolidation", "home_ownership": "RENT", "emp_years": 3, "total_acc": 12},
}

# --- Stage 2: the final test on 2015 ---------------------------------------
# FINAL RULES, fixed before looking at any 2015 profit. Do not change them.
# Approve 570 points or more, review 560 to 569, decline below 560 (set above).
# Costs: 5% a year, also 3% and 7% (set above).
RISK_SHIFT = 0.0550                # risk correction found on the 2014 loans
# Verdict: "held up" = the gain over approving everyone is clearly above zero, and per
# loan it is at least this share of the 2014 gain. "Got weaker" = a smaller or unclear
# gain. "Failed" = no gain at all.
HELD_UP_SHARE = 0.5

# --- Stage 2: the pricing check --------------------------------------------
PRICE_YEARS = (2013, 2014)         # find weak groups here, then check them on 2015
TERM_YEARS = (2010, 2013)          # years with finished 36- and 60-month loans
SCORE_BANDS = [660, 680, 700, 720, 740]   # credit score bands start here
DTI_BANDS = [0, 10, 20, 30]               # debt-to-income bands start here
WEAKEST_GROUPS = 5
MUCH_LESS = 2.0                    # "much less" = at least $2 less per $100 lent

# --- Stage 3: files for Tableau --------------------------------------------
# These only shape the dashboard files. They change no rule and no result.
DASHBOARD_YEARS = [2014, 2015]
LOWEST_SCORE_ROW = 539             # scores of 539 or less share one row, as some have a single loan
ANSWER_KEY_LINES = [540, 570, 600]
