"""Assignment inside nested brace blocks must update the nearest enclosing binding."""

from sloperator.runner import run_source


def run(source: str) -> str:
    result = run_source(source)
    assert result.stderr == "", result.stderr
    assert result.exit_code == 0
    return result.stdout


def test_nested_block_assignment_updates_nearest_enclosing_scope():
    source = (
        "slop score = 1✨\n"
        "{\n"
        "    slop score = 2✨\n"
        "    {\n"
        "        score = 3✨\n"
        "    }\n"
        "    hallucinate(score)✨\n"
        "}\n"
        "hallucinate(score)✨\n"
    )
    # The inner assignment must update the outer block's `score` (2 -> 3)
    # and must leave the global `score` at 1.
    assert run(source) == "3\n1\n"


def test_deeply_nested_assignment_updates_nearest_enclosing_binding():
    source = (
        "slop value = 1✨\n"
        "{\n"
        "    slop value = 2✨\n"
        "    {\n"
        "        slop value = 3✨\n"
        "        {\n"
        "            value = 4✨\n"
        "        }\n"
        "        hallucinate(value)✨\n"
        "    }\n"
        "    hallucinate(value)✨\n"
        "}\n"
        "hallucinate(value)✨\n"
    )
    assert run(source) == "4\n2\n1\n"


def test_sibling_blocks_do_not_share_block_scope():
    source = (
        "slop value = 1✨\n"
        "{\n"
        "    slop value = 2✨\n"
        "    value = 3✨\n"
        "}\n"
        "{\n"
        "    hallucinate(value)✨\n"
        "}\n"
        "hallucinate(value)✨\n"
    )
    # The first block's assignment only touches its own binding; the sibling
    # block and the global both still see 1.
    assert run(source) == "1\n1\n"
