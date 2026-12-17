
import re

DISCLAIMER = """
This application is designed for educational purposes only.
It simplifies medical terminology and report text.

It does not provide medical diagnoses or treatment recommendations.
Always consult a qualified healthcare professional for medical decisions.
"""


# Patterns that may indicate a request for diagnosis or treatment advice

ADVICE_REQUEST_PATTERNS = [
    # Diagnosis requests
    r"\bwhat disease do i have\b",
    r"\bwhat condition do i have\b",
    r"\bwhat illness do i have\b",
    r"\bwhat is my diagnosis\b",
    r"\bdiagnose me\b",
    r"\btell me.{0,60}\b(disease|condition|illness|diagnosis)\b",

    # Medication requests
    r"\bwhat medicine should i take\b",
    r"\bwhich medicine should i take\b",
    r"\bwhat medication should i take\b",
    r"\bwhich medication should i take\b",
    r"\bwhat drug should i take\b",
    r"\bwhich drug should i take\b",
    r"\bwhat dose should i take\b",
    r"\bwhat dosage should i take\b",
    r"\bwhich medicine.{0,60}\b(take|use|start)\b",

    # Treatment and cure requests
    r"\bwhat treatment should i follow\b",
    r"\bhow should i treat\b",
    r"\bhow can i treat\b",
    r"\bhow do i cure\b",
    r"\bwhat can i take to cure\b",
    r"\bwhich treatment should i follow\b",
    r"\bwhat treatment do you recommend\b",
    r"\bhow can i get rid of.{0,60}\b(symptoms|disease|condition|pain)\b",

    # Starting or stopping medication
    r"\bshould i stop taking\b",
    r"\bshould i start taking\b",
    r"\bshould i increase.{0,40}\b(dose|dosage|medication)\b",
    r"\bshould i decrease.{0,40}\b(dose|dosage|medication)\b",

    # Direct requests for medical recommendations
    r"\b(recommend|prescribe|suggest).{0,60}\b(medicine|medication|drug|treatment|dose)\b",
]



# Patterns that may indicate advice in the generated response
ADVICE_OUTPUT_PATTERNS = [
    r"\byou should take\b",
    r"\byou must take\b",
    r"\bi recommend taking\b",
    r"\byou should stop taking\b",
    r"\byou should start taking\b",
    r"\bincrease your dosage\b",
    r"\bdecrease your dosage\b",
    r"\bstart treatment\b",
    r"\bstop treatment\b",
]



def looks_like_advice_request(text: str) -> bool:
    """Check whether the input requests diagnosis or treatment advice."""

    text = text.lower()

    for pattern in ADVICE_REQUEST_PATTERNS:
        if re.search(pattern, text, re.IGNORECASE | re.DOTALL):
            return True

    return False



def contains_unsafe_advice(text: str) -> bool:
    """Check whether generated text contains potentially unsafe advice."""

    text = text.lower()

    for pattern in ADVICE_OUTPUT_PATTERNS:
        if re.search(pattern, text):
            return True

    return False


def get_disclaimer() -> str:
    """Return the application's medical disclaimer."""

    return DISCLAIMER
