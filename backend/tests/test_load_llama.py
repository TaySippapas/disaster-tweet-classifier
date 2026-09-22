"""Unit tests for the model loader's device/dtype selection.

The real weights are never downloaded here: transformers' loaders and
torch.cuda.is_available are patched out.
"""

import pytest
import torch

from app.models import load_llama


class FakeTokenizer:
    def __init__(self):
        self.eos_token = "<eos>"
        self.pad_token = None


@pytest.fixture
def capture_loader_kwargs(monkeypatch):
    calls = {}

    def fake_tokenizer_from_pretrained(base_model, token=None):
        calls["tokenizer"] = {"base_model": base_model, "token": token}
        return FakeTokenizer()

    def fake_model_from_pretrained(base_model, **kwargs):
        calls["model"] = {"base_model": base_model, **kwargs}
        return object()

    monkeypatch.setattr(
        load_llama.AutoTokenizer, "from_pretrained", staticmethod(fake_tokenizer_from_pretrained)
    )
    monkeypatch.setattr(
        load_llama.AutoModelForCausalLM, "from_pretrained", staticmethod(fake_model_from_pretrained)
    )
    return calls


def test_loads_on_cpu_in_float32_without_a_device_map(monkeypatch, capture_loader_kwargs):
    monkeypatch.setattr(torch.cuda, "is_available", lambda: False)

    load_llama.load_model(hf_token="test-token")

    # A string device_map routes through accelerate's meta-tensor path, which
    # breaks CPU-only loads — it must stay unset when there's no GPU.
    assert capture_loader_kwargs["model"]["device_map"] is None
    assert capture_loader_kwargs["model"]["dtype"] is torch.float32


def test_loads_on_gpu_in_float16_with_an_auto_device_map(monkeypatch, capture_loader_kwargs):
    monkeypatch.setattr(torch.cuda, "is_available", lambda: True)

    load_llama.load_model(hf_token="test-token")

    assert capture_loader_kwargs["model"]["device_map"] == "auto"
    assert capture_loader_kwargs["model"]["dtype"] is torch.float16


def test_passes_the_token_to_both_loaders(monkeypatch, capture_loader_kwargs):
    monkeypatch.setattr(torch.cuda, "is_available", lambda: False)

    load_llama.load_model(base_model="some/model", hf_token="test-token")

    assert capture_loader_kwargs["tokenizer"] == {"base_model": "some/model", "token": "test-token"}
    assert capture_loader_kwargs["model"]["token"] == "test-token"


def test_falls_back_to_the_hf_token_environment_variable(monkeypatch, capture_loader_kwargs):
    monkeypatch.setattr(torch.cuda, "is_available", lambda: False)
    monkeypatch.setenv("HF_TOKEN", "env-token")

    load_llama.load_model()

    assert capture_loader_kwargs["model"]["token"] == "env-token"


def test_pad_token_is_set_so_batched_generation_works(monkeypatch, capture_loader_kwargs):
    monkeypatch.setattr(torch.cuda, "is_available", lambda: False)

    _, tokenizer = load_llama.load_model(hf_token="test-token")

    assert tokenizer.pad_token == tokenizer.eos_token
