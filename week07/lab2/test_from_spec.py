from validators import is_valid_title


def test_normal_title_is_valid():
    assert is_valid_title("Club Championship 2026") is True


def test_empty_title_is_not_valid():
    assert is_valid_title("") is False


def test_only_spaces_title_is_not_valid():
    assert is_valid_title("     ") is False


def test_199_character_title_is_valid():
    assert is_valid_title("a" * 199) is True


def test_200_character_title_is_valid():
    assert is_valid_title("a" * 200) is True


def test_201_character_title_is_not_valid():
    assert is_valid_title("a" * 201) is False