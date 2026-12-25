# PulseIQ – Heart Disease Prediction & Health Analytics

**An Interactive Machine Learning-Based Heart Disease Prediction Dashboard**

PulseIQ is a machine learning-powered web application developed using Python, Scikit-learn, and Streamlit. It predicts the likelihood of heart disease based on patient health parameters and provides interactive analytics, model insights, assessment history, and downloadable patient reports.

## Features

- **Heart Disease Prediction:** Predicts Presence or Absence based on 13 patient health parameters.
- **Interactive Dashboard:** Displays assessment statistics and prediction analytics.
- **Model Insights:** Presents model evaluation metrics and performance visualizations.
- **Patient Assessment:** User-friendly interface for entering patient parameters.
- **Prediction Probabilities:** Displays predicted class probabilities.
- **Assessment History:** Search, filter, and review previous assessments.
- **PDF Reports:** Generate downloadable individual patient assessment reports.
- **CSV Export:** Export assessment history for further analysis.

## Machine Learning Model

- Algorithm: Logistic Regression
- Preprocessing: StandardScaler
- Architecture: Scikit-learn Pipeline
- Validation: Train-Test Split and 5-Fold Cross-Validation

### Model Performance

| Metric | Score |
|---|---:|
| Test Accuracy | 85.19% |
| Precision | 78.57% |
| Recall | 91.67% |
| F1-Score | 84.62% |
| ROC-AUC | 0.8986 |
| 5-Fold CV Mean Accuracy | 83.70% |

*These results are based on the project's evaluation dataset and do not establish clinical reliability.*

## Technologies Used

- Python
- Streamlit
- Pandas
- NumPy
- Scikit-learn
- Plotly
- Matplotlib
- ReportLab
- Pickle

## Project Structure

```text
PulseIQ-Heart-Disease-Prediction/
│
├── app.py
├── heart_disease_model.pkl
├── feature_names.pkl
├── requirements.txt
└── README.md
```

## Installation & Setup

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### 2. Navigate to the Project Folder

```bash
cd PulseIQ-Heart-Disease-Prediction
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the Application

```bash
python -m streamlit run app.py
```

The application will open in your browser at:

`http://localhost:8501`

## Disclaimer

PulseIQ is an educational machine learning project developed for learning and demonstration purposes. It is not a medical diagnostic tool and should not be used as a substitute for professional medical advice, diagnosis, or treatment.

## Future Improvements

- Permanent assessment storage using SQLite.
- Improved model explainability.
- Model comparison and optimization.
- Cloud deployment.
- Enhanced patient analytics.

---

**Developed as a Machine Learning and Healthcare Analytics Project.**
