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
