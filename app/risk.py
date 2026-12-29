"""The sum behind the app. It needs no data file and saves nothing."""
import json
import math
from pathlib import Path

MODEL = json.loads((Path(__file__).resolve().parent / "model.json").read_text())

# In the survey 1 is excellent and 5 is poor.
GENERAL_HEALTH = {"Excellent": 1, "Very good": 2, "Good": 3, "Fair": 4, "Poor": 5}


def age_group(age):
    """The survey has 13 age groups: 1 is 18 to 24, then one for every five years, and 13 is 80 or older."""
    return 1 if age < 25 else min((int(age) - 25) // 5 + 2, 13)


def bmi(weight_lb, height_in):
    return weight_lb / height_in ** 2 * 703


def chance(weight_lb, height_in, age, high_bp, general_health, high_chol):
    """The chance, from 0 to 1, that a person with these answers has diabetes or prediabetes."""
    answers = {
        "BMI": round(bmi(weight_lb, height_in)),   # the survey keeps BMI as a whole number
        "Age": age_group(age),
        "HighBP": int(high_bp),
        "GenHlth": GENERAL_HEALTH[general_health],
        "HighChol": int(high_chol),
    }
    total = MODEL["intercept"]
    for question, mean, scale, weight in zip(MODEL["questions"], MODEL["mean"], MODEL["scale"], MODEL["weight"]):
        total += (answers[question] - mean) / scale * weight
    return 1 / (1 + math.exp(-total))


def worth_a_test(value):
    return value >= MODEL["cut"]
