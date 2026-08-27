"""Wraps the base model + LoRA adapter for inference.

Prompt template, generation params, and answer parsing are copied verbatim
from the training/eval logic in notebooks/model.ipynb.
"""

import re

import torch
from peft import PeftModel

from app.core.config import settings
from app.models.load_llama import load_model
from app.schemas.predict import PredictResponse

SYSTEM_PROMPT = (
    "You are a disaster-tweet classifier. Given a tweet, decide if it describes a REAL, ACTUAL "
    "disaster/emergency event (fire, crash, flood, bombing, storm, shooting, etc happening in reality), "
    "as opposed to a tweet that merely uses disaster-related words metaphorically, jokingly, in song "
    "lyrics, or about something unrelated.\n"
    "Answer with exactly one line in this format:\nAnswer: YES\nor\nAnswer: NO"
)

ANSWER_RE = re.compile(r"answer\s*:\s*(yes|no)", re.IGNORECASE)


def build_prompt(tokenizer, text: str) -> str:
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": f"Tweet: {text}"},
    ]
    return tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)


def parse_is_disaster(generated_text: str) -> bool:
    match = ANSWER_RE.search(generated_text)
    return bool(match and match.group(1).upper() == "YES")


def disaster_score_from_scores(generated_ids: list[int], scores, yes_id: int, no_id: int) -> float | None:
    """Probability of "disaster" read off the model's logits at the token
    position where it commits to YES vs NO, restricted to just those two
    candidates. Returns None if that token never appears in the generation
    (e.g. the model didn't follow the expected "Answer: YES/NO" format).
    """
    step = next((i for i, tid in enumerate(generated_ids) if tid in (yes_id, no_id)), None)
    if step is None:
        return None
    step_logits = scores[step][0]
    yes_vs_no = torch.stack([step_logits[yes_id], step_logits[no_id]])
    probs = torch.softmax(yes_vs_no, dim=0)
    return probs[0].item()


class ClassifierService:
    """Lazily loads the base model + LoRA adapter on first use."""

    def __init__(self):
        self._model = None
        self._tokenizer = None
        self._yes_id = None
        self._no_id = None

    def _ensure_loaded(self):
        if self._model is not None:
            return
        model, tokenizer = load_model(base_model=settings.base_model, hf_token=settings.hf_token)
        model = PeftModel.from_pretrained(model, settings.lora_adapter_dir)
        model.eval()
        self._model = model
        self._tokenizer = tokenizer
        # The training target is the literal string "Answer: YES"/"Answer: NO",
        # so tokenizing " YES"/" NO" (leading space, no special tokens) gives the
        # same token the model actually emits at that position.
        self._yes_id = tokenizer(" YES", add_special_tokens=False)["input_ids"][0]
        self._no_id = tokenizer(" NO", add_special_tokens=False)["input_ids"][0]

    def predict(self, text: str) -> PredictResponse:
        self._ensure_loaded()
        prompt = build_prompt(self._tokenizer, text)
        inputs = self._tokenizer(prompt, return_tensors="pt").to(self._model.device)
        with torch.no_grad():
            output = self._model.generate(
                **inputs,
                max_new_tokens=10,
                do_sample=False,
                pad_token_id=self._tokenizer.eos_token_id,
                output_scores=True,
                return_dict_in_generate=True,
            )
        generated_ids = output.sequences[0][inputs["input_ids"].shape[1]:].tolist()
        generated_text = self._tokenizer.decode(generated_ids, skip_special_tokens=True)

        score = disaster_score_from_scores(generated_ids, output.scores, self._yes_id, self._no_id)
        is_disaster = parse_is_disaster(generated_text)
        if score is None:
            # Model didn't emit YES/NO as a single token in this generation;
            # fall back to a confident score matching the parsed text answer.
            score = 1.0 if is_disaster else 0.0

        return PredictResponse(
            text=text,
            is_disaster=is_disaster,
            label="disaster" if is_disaster else "not disaster",
            score=round(score, 4),
        )


_classifier: ClassifierService | None = None


def get_classifier() -> ClassifierService:
    global _classifier
    if _classifier is None:
        _classifier = ClassifierService()
    return _classifier
