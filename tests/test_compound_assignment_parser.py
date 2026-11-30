"""Parser support for compound assignment with `+=`.

Evaluator semantics are intentionally not covered yet: this stage only
recognizes and parses the operator.
"""

import pytest

from sloperator.errors import SlopSyntaxError
from sloperator.lexer import TokenType, tokenize
from sloperator.parser import parse
from sloperator.parser.ast import Assign, Literal


def parse_source(source: str):
    return parse(tokenize(source))


def test_plus_equal_tokenizes_as_one_operator():
    tokens = tokenize("score += 5✨")
    assert [token.type for token in tokens] == [
        TokenType.IDENTIFIER,
        TokenType.PLUS_EQUAL,
        TokenType.NUMBER,
        TokenType.SPARKLES,
        TokenType.EOF,
    ]
    assert tokens[1].lexeme == "+="


def test_plain_plus_still_tokenizes_as_plus():
    tokens = tokenize("score + 5")
    assert [token.type for token in tokens] == [
        TokenType.IDENTIFIER,
        TokenType.PLUS,
        TokenType.NUMBER,
        TokenType.EOF,
    ]


def test_parses_plus_equal_assignment():
    (statement,) = parse_source("score += 5✨")
    assert isinstance(statement, Assign)
    assert statement.name.lexeme == "score"
    assert statement.operator.type is TokenType.PLUS_EQUAL
    assert statement.operator.lexeme == "+="
    assert isinstance(statement.value, Literal)
    assert statement.value.value == 5


def test_plain_assignment_still_parses_as_equal():
    (statement,) = parse_source("score = 5✨")
    assert isinstance(statement, Assign)
    assert statement.operator.type is TokenType.EQUAL
    assert statement.operator.lexeme == "="


def test_plus_equal_assignment_parses_inside_a_block():
    (block,) = parse_source("{\n    score += 5✨\n}")
    (statement,) = block.statements
    assert isinstance(statement, Assign)
    assert statement.operator.type is TokenType.PLUS_EQUAL


def test_plus_equal_is_not_allowed_in_an_expression():
    with pytest.raises(SlopSyntaxError) as info:
        parse_source("hallucinate(score += 5)✨")
    assert info.value.line == 1
    assert info.value.message == "expected ')' after arguments, found '+='"


def test_plus_equal_assignment_requires_a_terminator():
    with pytest.raises(SlopSyntaxError) as info:
        parse_source("score += 5")
    assert info.value.line == 1
    assert info.value.message == "expected ✨ after assignment, but reached end of file"
