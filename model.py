
from llama_cpp import Llama
import os

MODEL_PATH = os.path.join(
    os.path.dirname(__file__),
    "qwen-medical-Q4_K_M.gguf"
)

def load_model():
    """Load the fine-tuned Qwen GGUF model using CPU."""

    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(
            f"Model file not found: {MODEL_PATH}"
        )

    model = Llama(
        model_path=MODEL_PATH,
        n_ctx=2048,
        n_threads=4,
        n_gpu_layers=0,
        verbose=False
    )

    return model


def simplify_text(model, tokenizer, text, max_new_tokens=256):
    """Simplify medical text using the fine-tuned model."""

    messages = [
        {
            "role": "system",
            "content": (
                "You are a medical text simplification assistant. "
                "Rewrite complex medical language in simple everyday English. "
                "Explain difficult medical terms while preserving important "
                "medical findings, numbers, negations, and uncertainty. "
                "Do not invent information or provide medical advice."
            )
        },
        {
            "role": "user",
            "content": (
                "Simplify the following medical text:\n\n" + text
            )
        }
    ]

    response = model.create_chat_completion(
        messages=messages,
        max_tokens=max_new_tokens,
        temperature=0.0
    )

    result = response["choices"][0]["message"]["content"]

    return result.strip()
