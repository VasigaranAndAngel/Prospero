from dataclasses import dataclass
from typing import override

from fuzzy_finder import (
    BaseChoice,
    IncrementalMatcher,
    compute_bonuses,
    fuzzy_match_targets,
)
from providers.base_result import BaseResult, ExecutionAction


@dataclass
class Choice(BaseChoice):
    search_targets: tuple[str, ...]
    score: int = 0
    matched: tuple[tuple[int, int, list[int]], ...] = ()


@dataclass(kw_only=True)
class _Result(BaseResult):
    @override
    def execute(self, action: ExecutionAction) -> None:
        pass


def _match(query: str, targets: tuple[str, ...]) -> tuple[tuple[int, int, list[int]], ...]:
    lowers = tuple(t.lower() for t in targets)
    bonuses = tuple(compute_bonuses(t) for t in targets)
    return fuzzy_match_targets(query, targets, lowers, bonuses)


def test_fuzzy_match_targets_returns_all_hits_best_first() -> None:
    matched = _match("abc", ("abc", "xabc", "nope"))

    assert [entry[0] for entry in matched] == [0, 1]
    assert matched[0][1] > matched[1][1]
    assert matched[1][2] == [1, 2, 3]
    assert all(len(entry) == 3 for entry in matched)


def test_fuzzy_match_targets_ties_go_to_earlier_target() -> None:
    matched = _match("abc", ("abc", "abc"))

    assert [entry[0] for entry in matched] == [0, 1]
    assert matched[0][1] == matched[1][1]


def test_fuzzy_match_targets_returns_empty_for_no_match_or_no_targets() -> None:
    assert _match("abc", ("xyz", "qrs")) == ()
    assert _match("abc", ()) == ()


def test_incremental_matcher_records_every_hit_and_uses_best_score() -> None:
    by_name = Choice(search_targets=("name", "Disable Headphone Configs"))
    by_alias = Choice(search_targets=("dhc", "other"))
    matcher = IncrementalMatcher([by_name, by_alias], limit=5)

    results = matcher.search("dhc")

    assert len(results) == 2
    assert by_alias.matched == ((0, by_alias.score, [0, 1, 2]),)
    assert by_name.matched[0][0] == 1
    assert by_name.matched[0][2] == [0, 8, 18]
    assert by_name.score == by_name.matched[0][1]

    # Extending the query keeps only choices whose targets still match.
    assert matcher.search("dhco") == [by_name]
    assert by_name.matched[0][2] == [0, 8, 18, 19]


def test_base_result_highlighted_uses_best_match_target() -> None:
    result = _Result(
        text="Notepad",
        search_targets=("Notepad", r"C:\Windows\System32\notepad.exe"),
        matched=((1, 42, [11, 12, 13]),),
    )

    assert result.highlighted() == r"C:\Windows\**S****y****s**tem32\notepad.exe"


def test_base_result_highlighted_falls_back_to_text_without_a_valid_match() -> None:
    assert _Result(text="Notepad").highlighted() == "Notepad"
    assert _Result(text="Notepad", matched=((5, 1, [0]),)).highlighted() == "Notepad"
