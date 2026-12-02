from ai import verify_evidence, find_unsupported_skills

RESUME = """SKILLS: Python, Docker, Kafka

PROJECTS
Built a Python tool that parses logs.
"""


def test_quote_found_in_resume_is_verified():
    items = verify_evidence("Built an API with Flask.", [{"evidence": "built an API"}])
    assert items[0]["verified"] is True


def test_quote_not_in_resume_is_not_verified():
    items = verify_evidence("Built an API with Flask.", [{"evidence": "Used Kafka"}])
    assert items[0]["verified"] is False


def test_empty_quote_is_not_verified():
    items = verify_evidence("Anything", [{"evidence": ""}])
    assert items[0]["verified"] is False


def test_quote_matching_ignores_case_quotes_and_whitespace():
    items = verify_evidence("Built   an API\nwith Flask", [{"evidence": "“built an api with flask”"}])
    assert items[0]["verified"] is True


def test_non_dict_items_are_skipped():
    assert verify_evidence("text", ["oops", None]) == []


def test_listed_but_unused_skills_are_flagged():
    assert find_unsupported_skills(RESUME) == ["Docker", "Kafka"]
