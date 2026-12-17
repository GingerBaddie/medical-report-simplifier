
import json
import re
import html
from pathlib import Path

import pandas as pd
import streamlit as st

from model import load_model
from glossary import find_terms, highlight_html
from safety import (
    looks_like_advice_request,
    contains_unsafe_advice,
    get_disclaimer
)


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

BASE_DIR = Path(__file__).parent
EVAL_DIR = BASE_DIR / "evaluation"

MAX_NEW_TOKENS = 256
MAX_SECTIONS = 12

DISCLAIMER = get_disclaimer()

SYSTEM_PROMPT = (
    "You are a medical text simplification assistant. "
    "Rewrite complex medical language in simple everyday English. "
    "Explain difficult medical terms while preserving important "
    "medical findings, numbers, negations, and uncertainty. "
    "Do not invent information or provide medical advice."
)

USER_PROMPT_TEMPLATE = (
    "Simplify the following medical text:\n\n{text}"
)


# --------------------------------------------------
# SAMPLE MEDICAL TEXTS
# --------------------------------------------------

SAMPLES = {
    "— choose a sample —": "",

    "Liver exam (clinical finding)": (
        "The liver may be enlarged, hard, or tender; massive "
        "hepatomegaly with easily palpable nodules signifies "
        "advanced disease."
    ),

    "Urinary symptoms": (
        "Frequency, urgency, and nocturia are due to incomplete "
        "emptying and rapid refilling of the bladder. Pain and "
        "dysuria are usually not present."
    ),

    "Synthetic blood test report": (
        "COMPLETE BLOOD COUNT\n"
        "Hemoglobin is 10.2 g/dL, consistent with mild anemia. "
        "White cell count shows mild leukocytosis. Platelets "
        "are within normal limits.\n\n"
        "BIOCHEMISTRY\n"
        "Fasting glucose is elevated, suggesting hyperglycemia. "
        "Serum creatinine is unremarkable. Total bilirubin is "
        "mildly raised."
    ),

    "Synthetic chest X-ray report": (
        "FINDINGS\n"
        "There is a patchy opacity in the right lower lobe, "
        "which may represent consolidation. A small left "
        "pleural effusion is noted. Mild cardiomegaly is present.\n\n"
        "IMPRESSION\n"
        "Bilateral findings; clinical correlation is recommended."
    )
}


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def split_sections(text):
    """Split report text into separate sections."""

    blocks = [
        block.strip()
        for block in re.split(r"\n\s*\n", text.strip())
        if block.strip()
    ]

    sections = []

    for block in blocks:

        lines = block.split("\n")
        title = ""

        if (
            len(lines) > 1
            and lines[0].strip().isupper()
            and len(lines[0].strip()) < 60
        ):
            title = lines[0].strip()
            block = "\n".join(lines[1:]).strip()

        sections.append((title, block))

    return sections


def flesch_reading_ease(text):
    """Calculate an approximate Flesch Reading Ease score."""

    words = re.findall(r"[A-Za-z']+", text)

    sentences = [
        sentence
        for sentence in re.split(r"[.!?]+", text)
        if sentence.strip()
    ]

    if not words or not sentences:
        return 0.0

    def syllables(word):

        word = word.lower()

        groups = re.findall(r"[aeiouy]+", word)
        count = len(groups)

        if word.endswith("e") and count > 1:
            count -= 1

        return max(count, 1)

    total_syllables = sum(syllables(word) for word in words)

    return (
        206.835
        - 1.015 * (len(words) / len(sentences))
        - 84.6 * (total_syllables / len(words))
    )


def readability_label(score):

    if score >= 80:
        return "Very easy"

    elif score >= 60:
        return "Easy / plain English"

    elif score >= 50:
        return "Fairly difficult"

    elif score >= 30:
        return "Difficult"

    else:
        return "Very difficult"


def format_metric(value):
    """Format numeric evaluation values safely."""

    if isinstance(value, (int, float)):
        return f"{value:.4f}"

    return str(value)


def get_evaluation_value(data, *keys):
    """Safely retrieve a nested evaluation value."""

    current = data

    for key in keys:

        if not isinstance(current, dict) or key not in current:
            return None

        current = current[key]

    return current


# --------------------------------------------------
# MODEL LOADING AND GENERATION
# --------------------------------------------------

@st.cache_resource(show_spinner="Loading fine-tuned Qwen model...")
def get_model():
    return load_model()



def generate(text, use_finetuned=True, temperature=0.0):
    """Generate simplified text using the fine-tuned GGUF model."""

    model = get_model()

    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        },
        {
            "role": "user",
            "content": USER_PROMPT_TEMPLATE.format(text=text)
        }
    ]

    response = model.create_chat_completion(
        messages=messages,
        max_tokens=MAX_NEW_TOKENS,
        temperature=temperature,
        top_p=0.9,
        repeat_penalty=1.1
    )

    result = response["choices"][0]["message"]["content"]

    return result.strip()



def simplify(text, backend, use_finetuned, temperature):

    if backend.startswith("Demo"):

        from glossary import annotate_rule_based

        return annotate_rule_based(text)

    return generate(
        text,
        use_finetuned=use_finetuned,
        temperature=temperature
    )


# --------------------------------------------------
# STREAMLIT PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Medical Report Simplifier",
    page_icon="🩺",
    layout="wide"
)


# --------------------------------------------------
# CUSTOM CSS
# --------------------------------------------------

st.markdown(
    """
    <style>

        mark {
            background: #fff3b0;
            padding: 0 3px;
            border-radius: 3px;
            cursor: help;
        }

        .result-box {
            background: #f4f9ff;
            border-left: 5px solid #2b7de9;
            padding: 12px 16px;
            border-radius: 6px;
            color: #10223a;
        }

        .orig-box {
            background: #f7f7f7;
            border-left: 5px solid #999;
            padding: 12px 16px;
            border-radius: 6px;
            color: #222;
        }

    </style>
    """,
    unsafe_allow_html=True
)


# --------------------------------------------------
# PAGE TITLE
# --------------------------------------------------

st.title("🩺 Medical Report Simplification Assistant")

st.caption(
    "Explains medical terms and report sections in plain language "
    "— no diagnosis, no treatment advice."
)

st.warning(DISCLAIMER)


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.header("Settings")

    backend = st.radio(
        "Backend",
        [
            "Fine-tuned model (Qwen + LoRA)",
            "Demo mode (no model, rule-based)"
        ],
        help="Demo mode does not use the trained AI model."
    )

    compare = False

    temperature = st.slider(
        "Creativity (temperature)",
        0.0,
        1.0,
        0.0,
        0.1,
        help="0 = deterministic, higher = more varied."
    )

    st.divider()

    st.markdown(
        "**Project:** Medical Report Simplification\n\n"
        "**Model:** Fine-tuned Qwen2.5-1.5B-Instruct (GGUF)\n\n"
        "**Inference:** llama.cpp (CPU)\n\n"
        "**Dataset:** Med-EASi"
    )


# --------------------------------------------------
# TABS
# --------------------------------------------------

tab_simplify, tab_eval, tab_about = st.tabs(
    [
        "✍️ Simplify",
        "📊 Model evaluation",
        "ℹ️ About & limits"
    ]
)


# --------------------------------------------------
# TAB 1: SIMPLIFICATION
# --------------------------------------------------

with tab_simplify:

    col1, col2 = st.columns(2)

    with col1:

        sample = st.selectbox(
            "Try a sample (public/synthetic text)",
            list(SAMPLES.keys())
        )

        default_text = SAMPLES[sample]

        text = st.text_area(
            "Paste a medical report or a section of it",
            value=default_text,
            height=300,
            placeholder="Paste public or synthetic medical text here..."
        )

        uploaded = st.file_uploader(
            "Or upload a .txt file",
            type=["txt"]
        )

        if uploaded is not None:

            text = uploaded.read().decode(
                "utf-8",
                errors="ignore"
            )

            st.info(
                f"Loaded {len(text)} characters from {uploaded.name}"
            )

        st.caption(
            "Do not enter real personal patient data. "
            "Use public or synthetic text."
        )

        run = st.button(
            "Simplify",
            type="primary",
            use_container_width=True
        )

    with col2:

        st.subheader("Plain-language explanation")

        if run:

            # Clear results from any previous request.

            st.session_state["results"] = []

            if not text.strip():

                st.error("Please enter some text first.")

            elif looks_like_advice_request(text):

                st.error(
                    "This appears to request a diagnosis or treatment "
                    "recommendation. This application only simplifies "
                    "medical text. Please consult a qualified healthcare professional."
                )

            else:

                sections = split_sections(text)

                if len(sections) > MAX_SECTIONS:

                    st.warning(
                        f"The report contains {len(sections)} sections. "
                        f"Only the first {MAX_SECTIONS} will be processed."
                    )

                    sections = sections[:MAX_SECTIONS]

                results = []

                try:

                    with st.spinner("Simplifying medical text..."):

                        for title, body in sections:

                            if not body.strip():
                                continue

                            ft = simplify(
                                body,
                                backend,
                                True,
                                temperature
                            )

                            base_out = None

                            if compare and not backend.startswith("Demo"):

                                base_out = simplify(
                                    body,
                                    backend,
                                    False,
                                    temperature
                                )

                            results.append(
                                (title, body, ft, base_out)
                            )

                    st.session_state["results"] = results

                except Exception as e:

                    st.error(
                        f"Could not run the application: {e}"
                    )

                    st.info(
                        "Check that the GGUF model file is present "
                        "in the project folder and llama-cpp-python is installed."
                    )

        results = st.session_state.get("results", [])

        if results:

            for title, body, ft, base_out in results:

                if title:
                    st.markdown(f"##### {title.title()}")

                st.markdown("**Original**")

                st.markdown(
                    f'<div class="orig-box">{highlight_html(body)}</div>',
                    unsafe_allow_html=True
                )

                st.markdown("**Simplified**")

                # Escape generated output before displaying HTML.

                safe_output = html.escape(ft).replace("\n", "<br>")

                st.markdown(
                    f'<div class="result-box">{safe_output}</div>',
                    unsafe_allow_html=True
                )

                if contains_unsafe_advice(ft):

                    st.error(
                        "Warning: This output may contain advice-like "
                        "wording. Do not treat it as medical advice."
                    )

                if base_out is not None:

                    with st.expander("Base Qwen output (comparison)"):

                        st.write(base_out)

                original_score = flesch_reading_ease(body)

                simplified_score = flesch_reading_ease(ft)

                m1, m2 = st.columns(2)

                m1.metric(
                    "Original readability",
                    f"{original_score:.0f}",
                    readability_label(original_score)
                )

                m2.metric(
                    "Simplified readability",
                    f"{simplified_score:.0f}",
                    readability_label(simplified_score)
                )

                st.divider()

            # ------------------------------------------
            # GLOSSARY TERMS
            # ------------------------------------------

            all_text = "\n".join(
                body for _, body, _, _ in results
            )

            terms = find_terms(all_text)

            st.subheader("📖 Medical terms explained")

            if terms:

                st.dataframe(
                    pd.DataFrame(
                        terms,
                        columns=["Medical term", "Plain meaning"]
                    ),
                    use_container_width=True,
                    hide_index=True
                )

                st.caption(
                    "Hover over highlighted words in the original text "
                    "to see their meanings."
                )

            else:

                st.caption(
                    "No glossary terms detected in this text."
                )

            # ------------------------------------------
            # DOWNLOAD RESULT
            # ------------------------------------------

            download_text = "\n\n".join(
                (
                    (f"## {title}\n" if title else "")
                    + f"ORIGINAL:\n{body}\n\nSIMPLIFIED:\n{simplified}"
                )
                for title, body, simplified, _ in results
            )

            download_text += "\n\n" + DISCLAIMER

            st.download_button(
                "Download result (.txt)",
                download_text,
                file_name="simplified_report.txt"
            )

        else:

            st.info(
                "Your simplified text will appear here."
            )


# --------------------------------------------------
# TAB 2: MODEL EVALUATION
# --------------------------------------------------

with tab_eval:

    st.subheader(
        "Base Qwen vs Fine-tuned Qwen "
        "(Med-EASi test set, 300 examples)"
    )

    result_path = EVAL_DIR / "evaluation_results.json"

    if result_path.exists():

        try:

            evaluation = json.loads(
                result_path.read_text(encoding="utf-8")
            )

            # ------------------------------------------
            # METRIC TABLE
            # ------------------------------------------

            metric_definitions = [
                ("ROUGE-1", ("ROUGE", "Base Qwen", "rouge1"),
                 ("ROUGE", "Fine-tuned Qwen", "rouge1")),

                ("ROUGE-2", ("ROUGE", "Base Qwen", "rouge2"),
                 ("ROUGE", "Fine-tuned Qwen", "rouge2")),

                ("ROUGE-L", ("ROUGE", "Base Qwen", "rougeL"),
                 ("ROUGE", "Fine-tuned Qwen", "rougeL")),

                ("BLEU", ("BLEU", "Base Qwen"),
                 ("BLEU", "Fine-tuned Qwen")),

                ("BERTScore F1", ("BERTScore", "Base Qwen", "f1"),
                 ("BERTScore", "Fine-tuned Qwen", "f1")),

                ("Flesch Reading Ease",
                 ("Readability_Flesch_Reading_Ease", "Base Qwen"),
                 ("Readability_Flesch_Reading_Ease", "Fine-tuned Qwen"))
            ]

            rows = []

            for name, base_keys, ft_keys in metric_definitions:

                base_value = get_evaluation_value(
                    evaluation, *base_keys
                )

                ft_value = get_evaluation_value(
                    evaluation, *ft_keys
                )

                if base_value is not None or ft_value is not None:

                    rows.append(
                        (
                            name,
                            format_metric(base_value)
                            if base_value is not None else "N/A",

                            format_metric(ft_value)
                            if ft_value is not None else "N/A"
                        )
                    )

            if rows:

                st.dataframe(
                    pd.DataFrame(
                        rows,
                        columns=[
                            "Metric",
                            "Base Qwen",
                            "Fine-tuned Qwen"
                        ]
                    ),
                    use_container_width=True,
                    hide_index=True
                )

            else:

                st.warning(
                    "No matching evaluation metrics were found "
                    "in the JSON file."
                )

            # ------------------------------------------
            # MANUAL EVALUATION
            # ------------------------------------------

            manual = evaluation.get("Manual_Evaluation")

            if manual:

                st.markdown(
                    f"**Manual evaluation** "
                    f"({manual.get('evaluation_examples', 'N/A')} "
                    f"examples, scale 1–5) "
                    f"— _{manual.get('status', 'Status not specified')}_"
                )

                criteria = manual.get("criteria", [])
                base_scores = manual.get("Base Qwen", [])
                ft_scores = manual.get("Fine-tuned Qwen", [])

                if criteria:

                    st.dataframe(
                        pd.DataFrame({
                            "Criterion": criteria,
                            "Base Qwen": base_scores,
                            "Fine-tuned Qwen": ft_scores
                        }),
                        use_container_width=True,
                        hide_index=True
                    )

        except Exception as e:

            st.error(
                f"Could not read evaluation results: {e}"
            )

    else:

        st.warning(
            "Evaluation results JSON file not found."
        )

    # ----------------------------------------------
    # EVALUATION GRAPHS
    # ----------------------------------------------

    st.subheader("Evaluation graphs")

    graphs = [
        "rouge_comparison.png",
        "bleu_comparison.png",
        "bertscore_comparison.png",
        "readability_comparison.png",
        "manual_evaluation_comparison.png"
    ]

    columns = st.columns(2)

    for i, graph in enumerate(graphs):

        graph_path = EVAL_DIR / graph

        if graph_path.exists():

            columns[i % 2].image(
                str(graph_path),
                caption=graph.replace("_", " ")
                .replace(".png", "").title()
            )

    # ----------------------------------------------
    # MODEL PREDICTIONS
    # ----------------------------------------------

    prediction_path = EVAL_DIR / "model_predictions.csv"

    if prediction_path.exists():

        with st.expander("Browse test-set predictions"):

            predictions = pd.read_csv(
                prediction_path,
                encoding="utf-8-sig"
            )

            st.dataframe(
                predictions,
                use_container_width=True
            )


# --------------------------------------------------
# TAB 3: ABOUT AND LIMITATIONS
# --------------------------------------------------

with tab_about:

    st.markdown(
        """
        ### How it works

        1. The user enters public or synthetic medical text.
        2. The report is divided into sections.
        3. Each section is simplified using Qwen2.5-1.5B-Instruct,
           fine-tuned with LoRA on the Med-EASi dataset.
        4. A built-in glossary identifies medical terms and provides
           their plain-language meanings.
        5. Basic safety checks identify certain diagnosis or
           treatment-related requests and potentially unsafe outputs.

        ### Technologies used

        - Python
        - Streamlit
        - Qwen2.5-1.5B-Instruct
        - LoRA fine-tuning
        - GGUF quantization
        - llama.cpp
        - llama-cpp-python
        - Pandas

        ### Limitations

        - The model has 1.5 billion parameters and can make mistakes.
        - It may omit important information or change the meaning
          of medical text.
        - Glossary definitions are general explanations and may
          not cover every medical context.
        - Pattern-based safety checks cannot guarantee that
          all unsafe content will be detected.
        - Evaluation metrics do not prove clinical accuracy.
        - Manual evaluation results should be interpreted
          according to their sample size and evaluation status.

        ### Important notice

        This application is an educational project, not a
        medical device. Always verify simplified text against
        the original report and consult a qualified healthcare
        professional for medical decisions.
        """
    )

    st.warning(DISCLAIMER)
