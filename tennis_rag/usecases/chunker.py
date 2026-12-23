import re
from typing import List, Dict, Any, Optional


DEFAULT_SPLIT_PATTERN = re.compile(
    r"(규\s*칙\s*\d+|Rule\s*\d+|Article\s*\d+|제\s*\d+\s*조|부\s*록\s*[IVX]+|APPENDIX\s*[IVX]+|Section\s*[A-Z])",
    flags=re.IGNORECASE,
)


def chunk_text(raw_text: str, source_name: str, max_len: int = 2000, split_pattern: Optional[re.Pattern] = None) -> List[Dict[str, Any]]:
    """Split document text into searchable chunks.

    Returns list of dicts with keys: source_file, rule_id, content, original_content
    """
    pattern = split_pattern or DEFAULT_SPLIT_PATTERN
    parts = pattern.split(raw_text)
    chunks: List[Dict[str, Any]] = []

    if parts and parts[0].strip():
        intro_text = parts[0].strip()
        chunks.append({
            "source_file": source_name,
            "rule_id": "Introduction",
            "content": f"[테니스 규칙 서론]\n{intro_text}",
            "original_content": intro_text,
        })

    for i in range(1, len(parts), 2):
        header = parts[i].strip()
        clean_header = re.sub(r"\s+", " ", header)
        # Remove spaces between Hangul syllables (e.g., '규  칙' -> '규칙')
        clean_header = re.sub(r'(?<=[\uac00-\ud7af])\s+(?=[\uac00-\ud7af])', '', clean_header)
        content = parts[i + 1].strip() if (i + 1) < len(parts) else ""
        if not content:
            continue

        enhanced_content = f"출처: {source_name} > {clean_header}\n내용: {content}"

        if len(enhanced_content) <= max_len:
            chunks.append({
                "source_file": source_name,
                "rule_id": clean_header,
                "content": enhanced_content,
                "original_content": content,
            })
        else:
            start = 0
            part_idx = 1
            while start < len(enhanced_content):
                end = min(start + max_len, len(enhanced_content))
                if end < len(enhanced_content):
                    space_pos = enhanced_content.rfind(" ", start, end)
                    if space_pos > start:
                        end = space_pos
                chunk_text_part = enhanced_content[start:end].strip()
                chunks.append({
                    "source_file": source_name,
                    "rule_id": f"{clean_header} (Part {part_idx})",
                    "content": chunk_text_part,
                    "original_content": content,
                })
                start = end
                part_idx += 1

    return chunks
