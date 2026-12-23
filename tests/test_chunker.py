import textwrap
from tennis_rag.usecases.chunker import chunk_text


def test_intro_and_header_split():
    raw = """
    서론 시작 내용
    규칙 1
    이 규칙의 내용입니다.
    Rule 2
    This is rule 2 text.
    """

    chunks = chunk_text(raw, "test.pdf", max_len=2000)

    # Introduction exists
    assert any(c["rule_id"] == "Introduction" for c in chunks)

    # Both headers present
    headers = [c["rule_id"] for c in chunks if c["rule_id"] != "Introduction"]
    assert any("규칙 1" in h for h in headers)
    assert any("Rule 2" in h for h in headers)


def test_original_content_present_and_clean_header():
    raw = "서론\n규  칙   10\n원문내용"
    chunks = chunk_text(raw, "file.pdf", max_len=2000)
    # Header cleaned
    headers = [c["rule_id"] for c in chunks if c["rule_id"] != "Introduction"]
    assert any(h.strip() == "규칙 10" for h in headers)

    # original_content exists
    for c in chunks:
        assert "original_content" in c


def test_long_content_splits_into_parts():
    header = "Rule 100"
    content = "A" * 5000
    raw = f"{header}\n{content}"
    chunks = chunk_text(raw, "long.pdf", max_len=2000)

    # Expect multiple parts and part labels in rule_id
    part_headers = [c["rule_id"] for c in chunks if "Part" in c["rule_id"]]
    assert len(part_headers) >= 2
    assert any("Part 1" in h for h in part_headers)

