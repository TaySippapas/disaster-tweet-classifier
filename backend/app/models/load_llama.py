"""Loads unsloth/Llama-3.2-1B-Instruct from Hugging Face for local use (LoRA training base)."""

import os

os.environ.setdefault("USE_TF", "0")  # avoid transformers probing a Keras 3 install it can't use

import torch
from dotenv import load_dotenv
from transformers import AutoModelForCausalLM, AutoTokenizer

load_dotenv()

BASE_MODEL = "unsloth/Llama-3.2-1B-Instruct"


def load_model(base_model: str = BASE_MODEL, hf_token: str | None = None):
    hf_token = hf_token or os.environ["HF_TOKEN"]
    cuda_available = torch.cuda.is_available()
    dtype = torch.float16 if cuda_available else torch.float32
    # "auto" makes accelerate compute a multi-device dispatch plan, which on a
    # CPU-only host can misjudge available memory and demand disk offloading
    # for a model this small. Pin straight to "cpu" in that case instead.
    device_map = "auto" if cuda_available else "cpu"

    tokenizer = AutoTokenizer.from_pretrained(base_model, token=hf_token)
    tokenizer.pad_token = tokenizer.eos_token

    model = AutoModelForCausalLM.from_pretrained(
        base_model,
        token=hf_token,
        dtype=dtype,
        device_map=device_map,
    )

    return model, tokenizer


if __name__ == "__main__":
    print("CUDA available:", torch.cuda.is_available())
    model, tokenizer = load_model()
    print(f"Loaded {BASE_MODEL} — {model.num_parameters():,} params")
