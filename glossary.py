
"""Small built-in glossary of medical terms (plain-language, general definitions only).

These are generic dictionary-style explanations. They are NOT diagnoses or advice.
"""
import re

GLOSSARY = {
    "hepatomegaly": "enlarged liver",
    "nocturia": "needing to urinate often at night",
    "dysuria": "pain or burning when urinating",
    "hematuria": "blood in the urine",
    "polyuria": "passing a large amount of urine",
    "hypertension": "high blood pressure",
    "hypotension": "low blood pressure",
    "tachycardia": "fast heart rate",
    "bradycardia": "slow heart rate",
    "arrhythmia": "irregular heartbeat",
    "dyspnea": "shortness of breath",
    "tachypnea": "fast breathing",
    "cyanosis": "bluish colour of skin due to low oxygen",
    "edema": "swelling caused by fluid build-up",
    "erythema": "redness of the skin",
    "pruritus": "itching",
    "pyrexia": "fever",
    "febrile": "having a fever",
    "afebrile": "without fever",
    "malaise": "a general feeling of being unwell",
    "fatigue": "extreme tiredness",
    "nausea": "feeling sick to the stomach",
    "emesis": "vomiting",
    "diarrhea": "frequent loose or watery stools",
    "dysphagia": "difficulty swallowing",
    "dyspepsia": "indigestion",
    "anemia": "low number of red blood cells or low haemoglobin",
    "leukocytosis": "higher than normal white blood cell count",
    "leukopenia": "lower than normal white blood cell count",
    "thrombocytopenia": "low platelet count (cells that help blood clot)",
    "hemoglobin": "protein in red blood cells that carries oxygen",
    "hematocrit": "percentage of blood made up of red blood cells",
    "platelets": "blood cells that help blood to clot",
    "hyperglycemia": "high blood sugar",
    "hypoglycemia": "low blood sugar",
    "hyperlipidemia": "high levels of fats (lipids) in the blood",
    "hypercholesterolemia": "high cholesterol in the blood",
    "hyperthyroidism": "overactive thyroid gland",
    "hypothyroidism": "underactive thyroid gland",
    "creatinine": "waste product in blood, used to check how well kidneys work",
    "bilirubin": "yellow substance made when red blood cells break down; checked for liver function",
    "proteinuria": "protein in the urine",
    "glycosuria": "sugar in the urine",
    "benign": "not cancerous",
    "malignant": "cancerous",
    "metastasis": "spread of disease (usually cancer) from one body part to another",
    "neoplasm": "abnormal growth of tissue (a tumour)",
    "lesion": "an area of abnormal tissue",
    "nodule": "a small lump or growth",
    "mass": "a lump or abnormal area of tissue",
    "carcinoma": "a type of cancer that begins in skin or lining tissues",
    "biopsy": "removal of a small tissue sample to examine under a microscope",
    "etiology": "the cause of a disease",
    "prognosis": "the likely course or outcome of a condition",
    "idiopathic": "of unknown cause",
    "chronic": "lasting a long time",
    "acute": "starting suddenly or lasting a short time",
    "bilateral": "on both sides",
    "unilateral": "on one side only",
    "palpable": "able to be felt by touch",
    "tender": "painful when touched",
    "distension": "swelling or stretching of a body part",
    "ascites": "fluid build-up in the abdomen",
    "jaundice": "yellowing of the skin and eyes",
    "cirrhosis": "long-term scarring of the liver",
    "hepatitis": "inflammation of the liver",
    "nephritis": "inflammation of the kidneys",
    "cystitis": "inflammation of the bladder",
    "gastritis": "inflammation of the stomach lining",
    "pneumonia": "infection of the lungs",
    "bronchitis": "inflammation of the airways in the lungs",
    "asthma": "condition where airways narrow and make breathing difficult",
    "myocardial infarction": "heart attack",
    "ischemia": "reduced blood supply to a body part",
    "infarct": "area of tissue damaged due to lack of blood supply",
    "stenosis": "abnormal narrowing of a passage in the body",
    "thrombosis": "blood clot inside a blood vessel",
    "embolism": "blockage of a blood vessel by a clot or other material",
    "aneurysm": "bulging, weakened area in a blood vessel wall",
    "effusion": "fluid collected in a space where it should not be",
    "consolidation": "lung area filled with fluid or material instead of air",
    "infiltrate": "substance or cells that have entered tissue where they are not normally found",
    "opacity": "a cloudy or white area seen on an X-ray",
    "atelectasis": "partial collapse of part of the lung",
    "cardiomegaly": "enlarged heart",
    "ecg": "test that records the electrical activity of the heart",
    "ekg": "test that records the electrical activity of the heart",
    "mri": "scan that uses magnets and radio waves to create detailed body images",
    "ct": "scan that uses X-rays to create detailed cross-section images",
    "ultrasound": "imaging that uses sound waves to look inside the body",
    "echocardiogram": "ultrasound scan of the heart",
    "endoscopy": "looking inside the body with a thin camera tube",
    "hba1c": "blood test showing average blood sugar over about 3 months",
    "tsh": "blood test used to check thyroid function",
    "lft": "liver function tests",
    "cbc": "complete blood count (a common blood test)",
    "bp": "blood pressure",
    "unremarkable": "nothing unusual found",
    "within normal limits": "in the normal range",
    "wnl": "within normal limits (in the normal range)",
    "etiologies": "causes",
    "sequelae": "later problems caused by a condition",
    "contraindicated": "not recommended because it could cause harm",
    "prophylaxis": "action taken to prevent a disease",
    "analgesic": "pain-relieving medicine",
    "antibiotic": "medicine that kills or stops the growth of bacteria",
    "antipyretic": "medicine that lowers fever",
    "diuretic": "medicine that makes the body pass more urine",
    "anticoagulant": "medicine that reduces blood clotting",
    "hesitancy": "difficulty starting to urinate",
    "intermittency": "urine flow that stops and starts",
    "incontinence": "loss of control over urination or bowel movements",
    "urinary retention": "being unable to empty the bladder fully",
}

# Longest terms first so that "myocardial infarction" wins over "infarct".
_TERMS_SORTED = sorted(GLOSSARY.keys(), key=len, reverse=True)
_PATTERN = re.compile(
    r"(?<![A-Za-z0-9])(" + "|".join(re.escape(t) for t in _TERMS_SORTED) + r")s?(?![A-Za-z0-9])",
    flags=re.IGNORECASE,
)


def find_terms(text: str):
    """Return a list of (term, meaning) found in the text, in order of first appearance."""
    seen, out = set(), []
    for m in _PATTERN.finditer(text):
        t = m.group(1).lower()
        if t not in seen:
            seen.add(t)
            out.append((t, GLOSSARY[t]))
    return out


def annotate_rule_based(text: str) -> str:
    """Very simple rule-based simplification: add plain meaning in brackets after each term.
    Used only by 'Demo mode' when the neural model is not loaded."""

    def repl(m):
        return f"{m.group(0)} ({GLOSSARY[m.group(1).lower()]})"

    return _PATTERN.sub(repl, text)


def highlight_html(text: str) -> str:
    """Return HTML where glossary terms are highlighted with a hover tooltip."""
    import html

    def repl(m):
        meaning = html.escape(GLOSSARY[m.group(1).lower()], quote=True)
        return f'<mark title="{meaning}">{html.escape(m.group(0))}</mark>'

    # Escape pieces between matches separately so tooltips stay valid HTML.
    parts, last = [], 0
    for m in _PATTERN.finditer(text):
        parts.append(html.escape(text[last:m.start()]))
        parts.append(repl(m))
        last = m.end()
    parts.append(html.escape(text[last:]))
    return "".join(parts).replace("\n", "<br>")
