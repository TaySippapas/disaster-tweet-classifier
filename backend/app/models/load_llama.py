"""Loads unsloth/Llama-3.2-1B-Instruct from Hugging Face for local use (LoRA training base)."""

import os

os.environ.setdefault("USE_TF", "0")  # avoid transformers probing a Keras 3 install it can't use

import torch
from dotenv import load_dotenv
from transformers import AutoModelForCausalLM, AutoTokenizer

load_dotenv()

BASE_MODEL = "unsloth/Llama-3.2-1B-Instruct"


def load_model():
    hf_token = os.environ["HF_TOKEN"]

    tokenizer = AutoTokenizer.from_pretrained(BASE_MODEL, token=hf_token)
    tokenizer.pad_token = tokenizer.eos_token

    model = AutoModelForCausalLM.from_pretrained(
        BASE_MODEL,
        token=hf_token,
        torch_dtype=torch.float16,
        device_map="auto",
    )

    return model, tokenizer


if __name__ == "__main__":
    print("CUDA available:", torch.cuda.is_available())
    model, tokenizer = load_model()
    print(f"Loaded {BASE_MODEL} — {model.num_parameters():,} params")
