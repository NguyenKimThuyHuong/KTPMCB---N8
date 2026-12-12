import json
import re

REQUIRED_KEYS = {"question", "topic", "options", "answer", "explanation"}
FENCE_PATTERN = re.compile(
    r"^\s*```(?:json)?\s*(.*?)\s*```\s*$",
    re.DOTALL | re.IGNORECASE,
)


def parse_ai_response_to_json(raw_text: str, expected_count: int) -> list[dict]:
    """Gỡ markdown code fence, parse JSON và kiểm tra schema + số lượng câu hỏi."""
    if not isinstance(raw_text, str) or not raw_text.strip():             # (1)
        raise ValueError("EMPTY_RESPONSE: Phản hồi từ AI rỗng.")

    cleaned = raw_text.strip()                                            # (2)
    fence_match = FENCE_PATTERN.match(cleaned)
    if fence_match:                                                       # (3)
        cleaned = fence_match.group(1).strip()

    try:                                                                  # (4)
        data = json.loads(cleaned)
    except json.JSONDecodeError as exc:
        raise ValueError(f"INVALID_JSON: Chuỗi JSON không hợp lệ ({exc.msg}).") from exc

    if not isinstance(data, list):                                        # (5)
        raise ValueError("SCHEMA_ERROR: Dữ liệu JSON gốc phải là một mảng (list).")

    if len(data) != expected_count:                                       # (6)
        raise ValueError(
            f"COUNT_MISMATCH: Mong đợi {expected_count} câu hỏi nhưng nhận được {len(data)}."
        )

    for idx, item in enumerate(data, start=1):                            # (7)
        if not isinstance(item, dict) or not REQUIRED_KEYS.issubset(item.keys()):  # (8)
            raise ValueError(f"SCHEMA_ERROR: Câu {idx} thiếu trường bắt buộc.")

        options = item["options"]
        if (                                                              # (9)
            not isinstance(options, list)
            or len(options) != 4
            or not all(isinstance(opt, str) and opt.strip() for opt in options)
        ):
            raise ValueError(f"SCHEMA_ERROR: Câu {idx} phải có đúng 4 đáp án không rỗng.")

        if (                                                              # (10)
            not isinstance(item["question"], str)
            or not item["question"].strip()
            or not isinstance(item["topic"], str)
            or not item["topic"].strip()
            or not isinstance(item["explanation"], str)
            or not item["explanation"].strip()
        ):
            raise ValueError(f"SCHEMA_ERROR: Câu {idx} có trường văn bản rỗng.")

        if item["answer"] not in options:                                 # (11)
            raise ValueError(
                f"SCHEMA_ERROR: Câu {idx} có đáp án không nằm trong danh sách options."
            )

    return data                                                           # (12)