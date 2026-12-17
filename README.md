# Medical Report Simplification Assistant

An AI-powered application that simplifies complex medical reports into easy-to-understand language using a fine-tuned Large Language Model (LLM).

**Live Application:** [https://medical-report-simplifier-ccet.streamlit.app/]

**GitHub Repository:** [https://github.com/GingerBaddie/medical-report-simplifier]

**Hugging Face Model:** https://huggingface.co/GingerBaddie/simplifier

---

## 1. Project Overview

Medical reports often contain complex terminology and technical language that can be difficult for ordinary people to understand.

The Medical Report Simplification Assistant aims to make medical information more accessible by converting complex medical text into simpler, everyday English.

The application uses a fine-tuned Qwen2.5-1.5B-Instruct model trained using LoRA and quantized into GGUF format for efficient CPU-based inference.

**Important:** This application is designed for educational purposes only. It does not provide medical diagnoses, treatment recommendations, or personalized medical advice.

## 2. Objectives

- Simplify complex medical terminology and report sections.
- Make medical information easier to understand.
- Preserve important medical findings, numbers, negations, and uncertainty.
- Provide explanations of selected medical terms.
- Implement safety checks to prevent diagnosis and treatment recommendations.
- Evaluate the performance of the fine-tuned model against the base model.

## 3. Features

- **AI-Powered Simplification:** Converts complex medical text into simpler language.
- **Fine-Tuned LLM:** Uses a Qwen2.5-1.5B-Instruct model fine-tuned with LoRA.
- **Medical Glossary:** Identifies and highlights selected medical terminology.
- **Safety Filtering:** Detects requests for diagnosis and treatment advice.
- **TXT File Upload:** Allows users to upload medical text files.
- **Evaluation Dashboard:** Displays model evaluation results and comparison graphs.
- **Readability Analysis:** Provides readability scores for simplified text.
- **Online Deployment:** Accessible through Streamlit Community Cloud.

## 4. Model and Dataset

### Base Model

Qwen2.5-1.5B-Instruct

### Fine-Tuning Technique

LoRA (Low-Rank Adaptation) with QLoRA-based 4-bit quantization during training.

### Dataset

Med-EASi

Hugging Face Dataset: https://huggingface.co/datasets/cbasu/Med-EASi

The dataset contains expert-written medical text and corresponding simplified versions.

Dataset split used:

| Split | Samples |
|---|---:|
| Training | 1,397 |
| Validation | 196 |
| Testing | 300 |

### Training Configuration

| Parameter | Value |
|---|---|
| Model | Qwen2.5-1.5B-Instruct |
| Fine-tuning | LoRA / QLoRA |
| Quantization during training | 4-bit NF4 |
| Epochs | 3 |
| Batch Size | 2 |
| Gradient Accumulation | 4 |
| Learning Rate | 0.0002 |
| Maximum Sequence Length | 512 |
| Optimizer | Paged AdamW 8-bit |
| Training Platform | Kaggle GPU |

### Model Optimization

After fine-tuning, the LoRA adapter was merged with the base model.

The merged model was converted into GGUF format and quantized using Q4_K_M for more efficient CPU-based inference.

Final model file: `qwen-medical-Q4_K_M.gguf`

## 5. Model Evaluation

The fine-tuned model was evaluated against the original base model using 300 test samples.

### Evaluation Results

| Metric | Base Model | Fine-Tuned Model |
|---|---:|---:|
| ROUGE-1 | 0.2438 | 0.3535 |
| ROUGE-2 | 0.0680 | 0.1839 |
| ROUGE-L | 0.1987 | 0.3085 |
| BLEU | 0.0356 | 0.1423 |
| BERTScore Precision | 0.8827 | 0.9041 |
| BERTScore Recall | 0.8930 | 0.8989 |
| BERTScore F1 | 0.8876 | 0.9012 |
| Flesch Reading Ease | 66.39 | 50.66 |

The fine-tuned model achieved higher ROUGE, BLEU, and BERTScore values than the base model.

The Flesch Reading Ease score decreased, indicating that readability was not improved according to this particular metric. Further readability evaluation is required.

### Evaluation Visualizations

The project includes comparison graphs for:

- ROUGE scores
- BLEU scores
- BERTScore
- Readability scores
- Manual evaluation

These visualizations are available in the `evaluation/` directory.

## 6. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| PyTorch | Model training |
| Hugging Face Transformers | Pretrained model handling |
| PEFT | LoRA fine-tuning |
| TRL | Supervised fine-tuning |
| Datasets | Dataset processing |
| llama.cpp | GGUF model inference |
| llama-cpp-python | Python integration for model inference |
| Streamlit | Frontend and application interface |
| Pandas | Data handling and evaluation |
| Google Colab / Kaggle | GPU-based model training |

## 7. System Architecture

The project follows two major stages:

**Model Development**
1. Load the pretrained Qwen2.5-1.5B-Instruct model.
2. Prepare and preprocess the Med-EASi dataset.
3. Fine-tune the model using QLoRA.
4. Evaluate the base and fine-tuned models.
5. Merge the LoRA adapter with the base model.
6. Convert and quantize the model into GGUF format.

**Application Development and Deployment**
1. Develop the Streamlit frontend.
2. Integrate the GGUF model using llama.cpp.
3. Implement medical glossary and safety filtering.
4. Integrate model evaluation visualizations.
5. Upload application source code to GitHub.
6. Host the GGUF model on Hugging Face.
7. Deploy the application using Streamlit Community Cloud.

## 8. Project Structure

```text
medical-report-simplifier/
│
├── app.py
├── model.py
├── glossary.py
├── safety.py
├── requirements.txt
├── .gitignore
│
└── evaluation/
    ├── evaluation_results.json
    ├── model_predictions.csv
    ├── rouge_comparison.png
    ├── bleu_comparison.png
    ├── bertscore_comparison.png
    ├── readability_comparison.png
    └── manual_evaluation_comparison.png
```

The GGUF model is hosted separately on Hugging Face and downloaded automatically when the application loads.

## 9. Installation and Local Setup

### Prerequisites

- Python 3.12
- Git
- Internet connection

### Step 1: Clone the repository

```bash
git clone https://github.com/GingerBaddie/medical-report-simplifier
```

### Step 2: Navigate to the project directory

```bash
cd medical-report-simplifier
```

### Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Run the application

```bash
streamlit run app.py
```

The application downloads the GGUF model from Hugging Face when required.

## 10. Deployment

The application is deployed using Streamlit Community Cloud.

Deployment architecture:

- **GitHub:** Stores the application source code.
- **Hugging Face:** Hosts the quantized GGUF model.
- **Streamlit Community Cloud:** Hosts and runs the web application.

Live Application: [https://medical-report-simplifier-ccet.streamlit.app/]

## 11. Limitations

- The application is intended for educational purposes and not clinical decision-making.
- The model may occasionally omit or incorrectly simplify information.
- Safety filtering uses predefined patterns and cannot guarantee detection of every unsafe request.
- Model performance depends on the quality and characteristics of the input text.
- The dataset covers selected medical simplification examples and may not represent every medical specialty.
- CPU inference and online hosting performance depend on available system resources.

## 12. Future Improvements

- Support for PDF medical report uploads.
- Expand the medical terminology glossary.
- Improve safety filtering and validation.
- Evaluate the model on larger and more diverse medical datasets.
- Improve readability while preserving medical accuracy.
- Optimize inference speed and deployment efficiency.

## 13. Disclaimer

This application is developed strictly for educational and informational purposes.

It simplifies medical terminology and report text but does not provide medical diagnoses, treatment recommendations, or professional healthcare advice.

Always consult a qualified healthcare professional for medical decisions.

## 14. Author

Developed as an academic project.

**Project:** Medical Report Simplification Assistant

**Model:** Fine-Tuned Qwen2.5-1.5B-Instruct

**Dataset:** Med-EASi

**Deployment:** Streamlit Community Cloud
