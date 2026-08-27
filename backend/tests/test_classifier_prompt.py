import torch

from app.services.classifier import SYSTEM_PROMPT, disaster_score_from_scores, parse_is_disaster


class FakeTokenizer:
    def apply_chat_template(self, messages, tokenize, add_generation_prompt):
        return f"[{messages[0]['content']}] [{messages[1]['content']}]"


def test_build_prompt_includes_system_and_user_content():
    from app.services.classifier import build_prompt

    prompt = build_prompt(FakeTokenizer(), "Fire downtown!")
    assert SYSTEM_PROMPT in prompt
    assert "Tweet: Fire downtown!" in prompt


def test_parse_is_disaster_true_on_yes():
    assert parse_is_disaster("Answer: YES") is True
    assert parse_is_disaster("answer:  yes") is True


def test_parse_is_disaster_false_on_no():
    assert parse_is_disaster("Answer: NO") is False


def test_parse_is_disaster_false_when_unparseable():
    assert parse_is_disaster("I'm not sure") is False


def _step_logits(vocab_size, yes_id, no_id, yes_logit, no_logit):
    logits = torch.zeros(1, vocab_size)
    logits[0, yes_id] = yes_logit
    logits[0, no_id] = no_logit
    return logits


def test_disaster_score_high_when_yes_logit_dominates():
    yes_id, no_id = 10, 20
    scores = [_step_logits(30, yes_id, no_id, yes_logit=5.0, no_logit=-5.0)]
    score = disaster_score_from_scores([yes_id], scores, yes_id, no_id)
    assert score > 0.99


def test_disaster_score_low_when_no_logit_dominates():
    yes_id, no_id = 10, 20
    scores = [_step_logits(30, yes_id, no_id, yes_logit=-5.0, no_logit=5.0)]
    score = disaster_score_from_scores([no_id], scores, yes_id, no_id)
    assert score < 0.01


def test_disaster_score_none_when_answer_token_missing():
    yes_id, no_id = 10, 20
    other_id = 99
    scores = [_step_logits(100, yes_id, no_id, yes_logit=1.0, no_logit=1.0)]
    score = disaster_score_from_scores([other_id], scores, yes_id, no_id)
    assert score is None
