import pytest
from privacy import redact_text


def test_email_phone_and_link_are_redacted():
    out = redact_text(
        "KAVYA NAIR | kavya@gmail.com | +91 98765 43210 | linkedin.com/in/kavya-nair"
    )
    assert "kavya@gmail.com" not in out
    assert "98765" not in out
    assert "linkedin.com" not in out
    assert "[EMAIL]" in out and "[PHONE]" in out and "[LINK]" in out


def test_bare_domain_and_mixed_case_link():
    out = redact_text("Portfolio: kavya.dev | LinkedIn.com/in/Kavya")
    assert out == "Portfolio: [LINK] | [LINK]"


def test_landline_with_brackets():
    assert redact_text("Phone: (0484) 123 4567") == "Phone: [PHONE]"


@pytest.mark.parametrize("text", [
    "Intern, Jun 2025 - Sep 2025",
    "B.Tech 2022 - 2026 2019 - 2021",
])
def test_year_ranges_are_not_treated_as_phone_numbers(text):
    assert redact_text(text) == text


def test_tech_names_that_look_like_domains_survive():
    text = "Skills: Socket.io, Node.js, ASP.NET"
    assert redact_text(text) == text


def test_empty_input():
    assert redact_text("") == ""
    assert redact_text(None) is None
