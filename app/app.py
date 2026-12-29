"""Diabetes risk check, for a Hugging Face Space or a computer: python app.py"""
import gradio as gr

from risk import GENERAL_HEALTH, MODEL, bmi, chance, worth_a_test


def check(weight, height, age, high_bp, general_health, high_chol):
    value = chance(weight, height, age, high_bp == "Yes", general_health, high_chol == "Yes")
    title = "Worth asking about a blood test" if worth_a_test(value) else "Below the level where we suggest a test"
    return (
        f"### {title}\n\n"
        f"The model expects about {max(1, round(value * 100))} in 100 people with these answers to have diabetes or prediabetes. "
        f"The survey average is {round(MODEL['average'] * 100)}. Your BMI is {bmi(weight, height):.1f}."
    )


with gr.Blocks(title="Diabetes risk check") as demo:
    gr.Markdown("# Diabetes risk check\nFive questions, compared with 229,474 answers to a 2015 health survey in the United States. Nothing you enter is saved.")
    with gr.Row():
        weight = gr.Slider(70, 400, step=1, value=160, label="Weight (lb)")
        height = gr.Slider(48, 84, step=1, value=66, label="Height (inches)")
        age = gr.Slider(18, 100, step=1, value=45, label="Age")
    general_health = gr.Radio(list(GENERAL_HEALTH), value="Good", label="In general, how is your health?")
    with gr.Row():
        high_bp = gr.Radio(["No", "Yes"], value="No", label="Have you been told you have high blood pressure?")
        high_chol = gr.Radio(["No", "Yes"], value="No", label="Have you been told you have high cholesterol?")
    button = gr.Button("Check", variant="primary")
    answer = gr.Markdown()
    gr.Markdown("A student project, not a diagnosis. It misses about one in four people who have diabetes, so see a doctor if something worries you.")
    button.click(check, [weight, height, age, high_bp, general_health, high_chol], answer)

if __name__ == "__main__":
    demo.launch()
