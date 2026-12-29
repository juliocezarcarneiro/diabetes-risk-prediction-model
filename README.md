# Early Diabetes Risk Prediction Model

Five questions find three in four people with diabetes or prediabetes in a CDC survey of 253,680 people. The price is a blood test suggested to 37 in 100, of whom 31% have it.

<sub>Python · scikit-learn · XGBoost · Tableau · Gradio</sub>

[Tableau dashboard](https://public.tableau.com/app/profile/shahab.eshghifard/viz/Book1_17491728312230/ExploringDiabetesRiskFactors) · [Presentation (PDF)](Early%20Diabetes%20Risk%20Prediction%20Presentation.pdf)

---

## Business problem

Diabetes is often diagnosed late, when prevention is harder and care is more expensive. Health planners need a simple way to identify people at higher risk from everyday health and lifestyle information, so they can focus screening and prevention.

## Approach

1. Data: CDC Behavioral Risk Factor Surveillance System (BRFSS) 2015, via Kaggle: 253,680 responses with BMI, activity, smoking, alcohol, blood pressure, cholesterol, age, sex and income.
2. Explore each risk factor against diabetes status (`Visualizations/`).
3. Use one survey file, remove repeated rows (229,474 left) and split before anything else: 60% to train, 20% to choose the cut point, 20% kept aside for the score (`train.py`).
4. Compare logistic regression, random forest and XGBoost on how well they rank people (AUC).
5. Set the cut point to find three in four people with diabetes, since a missed case costs more than an extra blood test.
6. Build the app from the five questions people can answer without a clinic (`app/`).

## Key findings

Scores on 45,895 people the models never saw:

| Model | Questions | AUC | Finds | Suggests a test to | Of those, have it |
|---|---:|---:|---:|---:|---:|
| XGBoost | 21 | 0.819 | 76% | 35% | 33% |
| Random forest | 21 | 0.816 | 77% | 36% | 33% |
| Logistic regression | 21 | 0.810 | 76% | 36% | 32% |
| **Logistic regression, in the app** | 5 | 0.803 | 75% | 37% | 31% |

- Five questions do almost the same job as all 21: BMI, age, general health, high blood pressure and high cholesterol.
- General health is the strongest of the five, followed by age, BMI and blood pressure.
- The model used matters less than the cut point. At the usual 50%, the same models find only 10% to 16% of people with diabetes while their accuracy looks better, at 85%.

### What changed from the first version

The first version reported 91% accuracy and found 76% of people with diabetes. Its training file joined three copies of the same survey, so most of the people used to test it had also been used to train it. On people it has never seen, the same forest finds 17%. The notebooks of the first version are kept in `Machine_Learning_Models/` and `diabetes_risk_predictor.ipynb` as a record; the numbers above replace theirs. The presentation still shows the old ones.

### Limits

- One survey in the United States in 2015, with answers people gave about themselves.
- Diabetes and prediabetes are counted together.
- It points to who should ask for a blood test. It is not a diagnosis.

## Visuals

| | |
|---|---|
| ![BMI vs diabetes](Visualizations/bmi%20vs%20diabetes.png) | ![Age vs diabetes](Visualizations/age%20vs%20diabetes.png) |
| ![General health vs diabetes](Visualizations/general%20health%20vs%20diabetes.png) | ![Blood pressure vs diabetes](Visualizations/blood%20pressure%20vs%20diabetes.png) |

<details>
<summary>More risk factors: income, cholesterol, physical activity, smoking, gender</summary>

![Income vs diabetes](Visualizations/income%20vs%20diabetes.png)
![Cholesterol vs diabetes](Visualizations/cholesterol%20vs%20diabetes.png)
![Physical activity vs diabetes](Visualizations/physical%20activity%20vs%20diabetes.png)
![Smoking vs diabetes](Visualizations/smoking%20vs%20diabetes.png)
![Gender vs diabetes](Visualizations/gender%20vs%20diabetes.png)

</details>

## How to run

```bash
git clone https://github.com/juliocezarcarneiro/diabetes-risk-prediction-model.git
cd diabetes-risk-prediction-model
pip install pandas scikit-learn xgboost pytest
python train.py          # trains, scores and writes app/model.json and results.json
python -m pytest tests

pip install -r app/requirements.txt
python app/app.py        # opens the app on your computer
```

To host the app on Hugging Face, put the four files in `app/` in a Gradio Space.

## Folder structure

```text
diabetes-risk-prediction-model/
├── train.py                      # split, train, score
├── results.json                  # every score quoted above
├── app/                          # the five question app and its model
├── tests/
├── Resources/                    # raw BRFSS data, cleaning and merging notebooks
├── Visualizations/               # risk factor charts
├── Machine_Learning_Models/      # first version, kept as a record
├── diabetes_risk_predictor.ipynb # first version, kept as a record
└── Early Diabetes Risk Prediction Presentation.pdf
```

## Team

Anqa Javed, Humaira Enayetullah, Julio Carneiro, Shahab Eshghifard
University of Toronto Data Analytics Bootcamp

Data: [Diabetes Health Indicators Dataset (Kaggle)](https://www.kaggle.com/datasets/alexteboul/diabetes-health-indicators-dataset), from the CDC BRFSS 2015 survey.

## Contact

Julio Carneiro · Data Analyst · Toronto, ON
[LinkedIn](https://www.linkedin.com/in/juliocezarcarneiro/) · [Portfolio](https://github.com/juliocezarcarneiro) · [Email](mailto:juliocezarcarneiro@outlook.com)
