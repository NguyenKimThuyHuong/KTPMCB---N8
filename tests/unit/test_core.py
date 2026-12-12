import json
import pytest

from app.gemini_client import generate_quiz
from app.parser import parse_ai_response_to_json
from app.validators import MAX_FILE_BYTES, validate_input_file

VALID_ITEM = {
    "question": "Phần tử arr[0] là gì?",
    "topic": "Mảng",
    "options": ["A. Phần tử đầu", "B. Phần tử cuối", "C. Độ dài", "D. Con trỏ"],
    "answer": "A. Phần tử đầu",
    "explanation": "Chỉ số bắt đầu từ arr[0] (chứa dấu ] trong giải thích).",
}


@pytest.mark.parametrize(
    "filename,size_bytes,extracted_text,question_count,difficulty,expected_valid,expected_code",
    [
        # Hợp lệ & biên hợp lệ (1, 5, 20, 50 câu; 1 byte & 5 MB)
        ("bai1.pdf", 1, "Nội dung hợp lệ", 1, "Dễ", True, None),
        ("bai1.txt", 1024, "Nội dung hợp lệ", 5, "Trung bình", True, None),
        ("bai1.docx", MAX_FILE_BYTES, "Nội dung hợp lệ", 20, "Khó", True, None),
        ("bai1.pdf", 2048, "Nội dung hợp lệ", 50, "Dễ", True, None),
        # Đường cơ sở & biên không hợp lệ
        ("", 100, "Nội dung", 5, "Dễ", False, "INVALID_EXTENSION"),
        ("tailieu.exe", 100, "Nội dung", 5, "Dễ", False, "INVALID_EXTENSION"),
        ("bai1.pdf", 0, "Nội dung", 5, "Dễ", False, "INVALID_FILE_SIZE"),
        ("bai1.pdf", MAX_FILE_BYTES + 1, "Nội dung", 5, "Dễ", False, "INVALID_FILE_SIZE"),
        ("scan.pdf", 1024, "   \n\t  ", 5, "Dễ", False, "EMPTY_TEXT"),
        ("scan.pdf", 1024, None, 5, "Dễ", False, "EMPTY_TEXT"),
        ("bai1.pdf", 1024, "Nội dung", 0, "Dễ", False, "INVALID_QUESTION_COUNT"),
        ("bai1.pdf", 1024, "Nội dung", 51, "Dễ", False, "INVALID_QUESTION_COUNT"),
        ("bai1.pdf", 1024, "Nội dung", True, "Dễ", False, "INVALID_QUESTION_COUNT"),
        ("bai1.pdf", 1024, "Nội dung", 5.5, "Dễ", False, "INVALID_QUESTION_COUNT"),
        ("bai1.pdf", 1024, "Nội dung", 5, "Siêu khó", False, "INVALID_DIFFICULTY"),
    ],
)
def test_validate_input_file(
    filename,
    size_bytes,
    extracted_text,
    question_count,
    difficulty,
    expected_valid,
    expected_code,
):
    result = validate_input_file(
        filename, size_bytes, extracted_text, question_count, difficulty
    )
    assert result.is_valid is expected_valid
    assert result.error_code == expected_code


def test_parse_ai_response_with_markdown_fence_and_brackets():
    raw = f"```json\n{json.dumps([VALID_ITEM], ensure_ascii=False)}\n```"
    parsed = parse_ai_response_to_json(raw, expected_count=1)
    assert len(parsed) == 1
    assert parsed[0]["answer"] == "A. Phần tử đầu"


@pytest.mark.parametrize(
    "raw_text,expected_count,error_prefix",
    [
        ("   ", 1, "EMPTY_RESPONSE"),
        ("{không phải json", 1, "INVALID_JSON"),
        ('{"question": "x"}', 1, "SCHEMA_ERROR"),
        (json.dumps([VALID_ITEM], ensure_ascii=False), 2, "COUNT_MISMATCH"),
        (
            json.dumps([{k: v for k, v in VALID_ITEM.items() if k != "topic"}], ensure_ascii=False),
            1,
            "SCHEMA_ERROR",
        ),
        (
            json.dumps([{**VALID_ITEM, "options": ["A. 1", "B. 2"]}], ensure_ascii=False),
            1,
            "SCHEMA_ERROR",
        ),
        (
            json.dumps([{**VALID_ITEM, "explanation": "  "}], ensure_ascii=False),
            1,
            "SCHEMA_ERROR",
        ),
        (
            json.dumps([{**VALID_ITEM, "answer": "Z. Sai"}], ensure_ascii=False),
            1,
            "SCHEMA_ERROR",
        ),
    ],
)
def test_parse_ai_response_errors(raw_text, expected_count, error_prefix):
    with pytest.raises(ValueError, match=f"^{error_prefix}:"):
        parse_ai_response_to_json(raw_text, expected_count=expected_count)


@pytest.mark.parametrize(
    "scenario,expected_status,expected_attempts",
    [
        ("SUCCESS", "SUCCESS", 1),
        ("RATE_LIMIT_429", "RATE_LIMIT_429", 3),
        ("TIMEOUT", "TIMEOUT", 1),
        ("INVALID_JSON", "INVALID_JSON", 1),
        ("PARTIAL_COUNT", "COUNT_MISMATCH", 1),
        ("SCHEMA_ERROR", "SCHEMA_ERROR", 1),
    ],
)
def test_generate_quiz_mock_states(scenario, expected_status, expected_attempts):
    slept = []
    res = generate_quiz(
        "Tài liệu kiểm thử",
        2,
        "Dễ",
        mode="mock",
        mock_scenario=scenario,
        use_cache=False,
        max_retries=2,
        backoff_seconds=1.5,
        sleep_fn=slept.append,
    )
    assert res.status == expected_status
    assert res.attempts == expected_attempts
    if scenario == "RATE_LIMIT_429":
        assert slept == [1.5, 3.0]