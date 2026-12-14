# TrustLens

**A Trust Analytics Dashboard for Generative AI Recommendations in E-Commerce**

TrustLens is a Streamlit-based research dashboard developed for the study:

**«ارائه چارچوب عوامل مؤثر بر اعتماد مشتریان به توصیه‌های هوش مصنوعی مولد در پلتفرم‌های تجارت الکترونیک»**

The application supports exploratory analysis of customer trust factors related to generative AI recommendations in e-commerce platforms.

## Research variables

The dashboard works with seven potential trust-related factors:

- Transparency
- Information quality
- Recommendation fit
- Interaction quality
- Human-likeness
- Privacy
- Reliability

It also analyzes two outcome variables: **customer trust** and **intention to use**.

## Main features

- CSV data upload and validation
- Descriptive statistics and factor ranking
- Summary metrics for customer trust and intention to use
- Interactive visualizations for exploratory analysis
- Data management within the dashboard

## Project structure

```text
TrustLens/
├── app.py
├── main.py
├── preprocessing.py
├── trust_analysis.py
├── visualization.py
├── requirements.txt
├── README.md
└── data/
    └── sample_data.csv
```

## Requirements

- Python 3
- pip

Install the required Python packages:

```bash
pip install -r requirements.txt
```

## Run the dashboard

Run the following command from the project root directory:

```bash
streamlit run app.py
```

Streamlit will provide a local address in the terminal. Open that address in a web browser to use the dashboard.

## Dataset format

The dashboard expects a CSV file containing these nine numeric columns:

```text
transparency
information_quality
recommendation_fit
interaction_quality
human_likeness
privacy
reliability
trust
intention_to_use
```

Values are expected to be on a 1-to-5 scale. The included file `data/sample_data.csv` is the dataset currently configured for the repository. Do not upload identifiable or otherwise confidential respondent information.

## Scope and limitations

TrustLens is an exploratory data-analysis dashboard. Its descriptive statistics and visualizations help inspect patterns in the available responses. They do not, by themselves, establish causality or confirm the proposed research hypotheses. The dashboard should not be described as a trained machine-learning model or as a completed PLS-SEM/IPMA analysis.

## Repository

Source code and project documentation are available in this GitHub repository:
https://github.com/niloofarnazemi0-sudo/TrustLens
