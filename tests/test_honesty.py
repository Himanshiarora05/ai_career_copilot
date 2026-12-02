from honesty import find_unsupported

ORIG = (
    "Built 12 endpoints in PostgreSQL and Flask. "
    "Cut latency from 420 ms to 180 ms. Handled 40,000 transactions."
)


def test_supported_rewrite_has_no_flags():
    # SQL is implied by PostgreSQL, 12 and Flask are in the original
    assert find_unsupported(ORIG, "Built 12 endpoints using SQL and Flask") == []


def test_new_number_and_new_tools_are_flagged():
    flags = find_unsupported(ORIG, "Cut latency by 57% with Redis and Docker")
    assert "number: 57%" in flags
    assert "term: redis" in flags
    assert "term: docker" in flags


def test_40k_matches_40000_but_new_percentage_is_flagged():
    flags = find_unsupported(ORIG, "Processed 40K transactions, up 12%")
    assert flags == ["number: 12%"]


def test_placeholders_are_allowed():
    assert find_unsupported(ORIG, "Cut latency by [X%] using Flask") == []


def test_alias_counts_as_present():
    assert find_unsupported("Used Postgres daily", "Used PostgreSQL daily") == []
