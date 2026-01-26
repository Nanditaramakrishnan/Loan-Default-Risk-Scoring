![python](https://img.shields.io/badge/python-3.8+-blue.svg) ![license](https://img.shields.io/badge/license-Academic-green.svg) ![status](https://img.shields.io/badge/status-Active-brightgreen.svg)

# Loan Default Risk Scoring with Model Blending

## Overview  
Loan Default Risk Scoring with Model Blending is a loan eligibility prediction project focused on advanced feature engineering, balanced sampling, and multi-model ROC-AUC optimization through score-weighted ensembling. It builds a robust credit risk scoring pipeline that combines several classifiers to improve discrimination between likely defaulters and reliable borrowers.

- Predicts the probability of loan default for individual applicants.  
- Emphasizes model robustness via stratified cross-validation and bagging.  
- Demonstrates how careful feature design and ensembling can outperform single models on structured tabular data.

**Dataset**  
- Public loan default dataset from Kaggle (Playground Series S4E10), used solely as the data source.  
- All feature engineering, modeling pipeline, sampling logic, and ensembling are implemented from scratch for this project.

---

## Key Features  

- **Advanced feature engineering**:  
  - Interaction features (age-income interaction, loan to employment-length ratio, income to age, loan-to-income ratio).
  - Domain-inspired ratios (debt-to-income, interest-to-income, income-to-credit-history, loan per year employed).
  - Non-linear transformations (squared age, log-transformed income and loan amounts) and discrete binning for age, income, and loan size to capture non-linear risk bands.

- **Robust preprocessing pipeline**:  
  - Numerical pipeline with median imputation and standardization.  
  - Categorical pipeline with most-frequent imputation and one-hot encoding.  
  - Unified `ColumnTransformer` and `Pipeline` to ensure consistent transforms across train and test data.

- **Balanced sampling strategy**:  
  - Custom helper to perform both down-sampling of the majority class and up-sampling of the minority class.  
  - Alternates between down-sampling and up-sampling across bags to reduce bias/variance and combat class imbalance in loan default labels.

- **Risk-aware feature design**:  
  - Composite risk flags combining credit bureau default history (`cb_person_default_on_file`) with loan grade (`loan_grade`) to produce a **risk interaction** feature that weights interest rate by high-risk profiles.

- **Model zoo with ensembling**:  
  - Multiple base learners trained on the same feature space:  
    - Random Forest  
    - Gradient Boosting (sklearn)  
    - Logistic Regression  
    - Multi-Layer Perceptron (MLP)  
    - Optional: XGBoost and LightGBM when libraries are available.

---

## Modeling and Blending  

### Cross-validation and bagging  

The training loop uses an enhanced stratified cross-validation scheme to generate reliable out-of-fold (OOF) predictions and test-time ensembles.

- Stratified K-Fold with:  
  - 5 folds, shuffling, and fixed random seed for reproducibility.  
- Within each fold:  
  - Multiple "bags" (re-trainings) per model, alternating between down-sampling and up-sampling of the training split.  
  - Each bag produces predictions for the validation fold and the test set.  
- OOF predictions:  
  - Validation predictions from each bag are averaged to obtain fold-level OOF estimates.  
  - Final OOF vector is built across all folds, enabling robust ROC-AUC estimation.  
- Test predictions:  
  - Test probabilities from each fold and bag are averaged, yielding a stable ensemble prediction per model.

### Models  

The project supports several classifiers under a unified interface:

| Model name        | Library         | Purpose                                      |
|-------------------|-----------------|----------------------------------------------|
| Random Forest     | scikit-learn    | Strong baseline, feature importance analysis |
| Logistic Regression | scikit-learn  | Interpretable linear baseline                |
| Gradient Boosting | scikit-learn    | Non-linear tree ensemble                     |
| MLPClassifier     | scikit-learn    | Neural network for tabular data              |
| XGBoost (optional) | xgboost        | Gradient boosted trees (if installed)        |
| LightGBM (optional) | lightgbm      | Efficient GBDT with class weights            |

Each model is instantiated with tuned hyperparameters appropriate for imbalanced binary classification (e.g., tree depth limits, class weights, regularization, and early stopping for MLP).

### Advanced blending  

To exploit model diversity, the project implements an advanced blending strategy across models using their OOF performance.

- Collects OOF prediction vectors and mean ROC-AUC scores for each successfully trained model.  
- Supports multiple blending schemes:  
  - **Score-weighted** (default): weights each model by its validation ROC-AUC relative to the worst model, ensuring no model gets zero weight.  
  - Rank-weighted: weights models based on performance rank.  
  - Equal-weighted: simple average of all models.

In the default configuration:

- Score-weighted blending consistently outperforms individual base learners on OOF ROC-AUC.  
- Final predictions reflect complementary strengths of tree-based models, linear baselines, and neural networks.

The script reports:

- Per-model ROC-AUC per fold and bag.  
- Mean and standard deviation of ROC-AUC across folds.  
- Final blended OOF ROC-AUC.  
- Per-model score and blend weight summary.

---

## Feature Importance  

To better understand what drives default risk, the project includes a feature importance analysis stage.

- Trains a Random Forest on the full preprocessed training set.  
- Computes and sorts feature importances.  
- Prints out the top-N most important features (e.g., contributions from income, loan amount, debt-to-income ratio, risk flags, and credit history length).

This step highlights which engineered ratios and interaction terms have the greatest impact on model predictions, supporting interpretability and future feature refinement.

---

## Setup and Usage  

### Project structure (suggested)

- `main.py` - main training, validation, and blending script (contains preprocessing, CV, and submission logic).  
- `data/` - directory where the user places:  
  - `train.csv`  
  - `test.csv` (downloaded from Kaggle Playground S4E10).  
- `requirements.txt` - Python dependencies.  
- `outputs/` (optional) - folder where submission files can be stored, or saved in project root.

### Dependencies  

The project relies on a standard Python data-science stack:

- `python` (3.x)  
- `numpy`  
- `pandas`  
- `scikit-learn`  
- `scipy`  
- `xgboost` (optional)  
- `lightgbm` (optional)

### Getting started  

1. Clone the repository and navigate into it.  
2. Create and activate a virtual environment (recommended).  
3. Install dependencies:  
   ```bash
   pip install -r requirements.txt
   ```
4. Download the Kaggle Playground S4E10 Loan Default dataset and place `train.csv` and `test.csv` under `data/`.

### Running the pipeline  

- Execute the main script:

```bash
python main.py
```

- The script will:  
  - Preprocess train and test data using the enhanced feature engineering pipeline.  
  - Analyze feature importance with a Random Forest.  
  - Train multiple models with stratified K-fold cross-validation and bagging.  
  - Blend OOF and test predictions using score-weighted ensembling.  
  - Compute final blended OOF ROC-AUC.  
  - Save a submission file named:

```text
submission_enhanced_<final_score>_<timestamp>.csv
```

either in the project root or `outputs/` directory (as configured in the script).

---

## Role and Future Enhancements  

**Author role**  
- Designed and implemented the end-to-end modeling pipeline for loan default risk scoring, including advanced feature engineering, balanced sampling, stratified cross-validation, model zoo management, and score-weighted blending.

**Potential next steps**  

- Add calibration (e.g., Platt scaling or isotonic regression) to improve probability calibration for downstream decision thresholds.  
- Integrate SHAP or permutation importance for model-agnostic interpretability.  
- Wrap the trained ensemble into a lightweight API for real-time loan eligibility scoring.  
- Extend evaluation with additional metrics such as PR-AUC and cost-sensitive metrics that reflect business impact of false positives vs false negatives.
