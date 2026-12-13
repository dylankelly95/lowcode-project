from app import _slugify


def test_slugify_uses_fallback_when_no_letters_or_numbers():
    # 1. Arrange (decide inputs)
    text = "!!!"
    fallback = "sec_default"

    # 2. Act (run your function)
    result = _slugify(text, fallback)

    # 3. Assert (check the outcome)
    assert result == "sec_default"
