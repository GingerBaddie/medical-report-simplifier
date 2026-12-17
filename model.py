
from llama_cpp import Llama
from huggingface_hub import hf_hub_download


REPO_ID = "GingerBaddie/simplifier"
MODEL_FILE = "qwen-medical-Q4_K_M.gguf"


def load_model():
    """Download and load the fine-tuned GGUF model."""

    model_path = hf_hub_download(
        repo_id=REPO_ID,
        filename=MODEL_FILE
    )

    model = Llama(
        model_path=model_path,
        n_ctx=2048,
        n_threads=4,
        n_gpu_layers=0,
        verbose=False
    )

    return model
