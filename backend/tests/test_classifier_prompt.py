from app.services.classifier import SYSTEM_PROMPT, parse_is_disaster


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
