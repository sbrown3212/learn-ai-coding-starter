import pytest

from sloperator.runner import run_source


def run(source: str) -> str:
    result = run_source(source)
    assert result.stderr == "", result.stderr
    assert result.exit_code == 0
    return result.stdout


def fails(source: str) -> str:
    result = run_source(source)
    assert result.exit_code == 1
    return result.stderr.rstrip("\n")


def test_compound_assignment_adds_to_current_value():
    source = "slop n = 2✨\nn += 3 * 4✨\nhallucinate(n)✨ "
    assert run(source) == "14\n"


def test_compound_assignment_updates_nearest_enclosing_binding():
    source = (
        "slop n = 1✨\n"
        "{\n"
        "    slop n = 10✨\n"
        "    {\n"
        "        n += 5✨\n"
        "    }\n"
        "    hallucinate(n)✨\n"
        "}\n"
        "hallucinate(n)✨\n"
    )
    assert run(source) == "15\n1\n"


def test_compound_assignment_concatenates_strings():
    source = "slop word = “slop”✨\nword += “✨”✨\nhallucinate(word)✨"
    assert run(source) == "slop✨\n"


def test_compound_assignment_to_loadbearing_is_a_runtime_error():
    source = "loadbearing n = 1✨\nn += 1✨"
    assert fails(source) == ("SlopLang runtime error at line 2: cannot assign to loadbearing 'n'")


def test_compound_assignment_to_undefined_variable_is_a_runtime_error():
    assert fails("n += 1✨") == ("SlopLang runtime error at line 1: undefined variable 'n'")


def test_compound_assignment_rejects_mixed_types():
    source = "slop n = 1✨\nn += “x”✨"
    assert fails(source) == (
        "SlopLang runtime error at line 2: operands of '+=' must both be numbers or both be "
        "strings, got number and string"
    )


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("slop n = 1✨\nn += 0✨\nhallucinate(n)✨", "1\n"),
        ("slop n = 5✨\nn += -2✨\nhallucinate(n)✨", "3\n"),
        ("slop n = 2✨\nn += n✨\nhallucinate(n)✨", "4\n"),
    ],
)
def test_compound_assignment_variants(source: str, expected: str):
    assert run(source) == expected
