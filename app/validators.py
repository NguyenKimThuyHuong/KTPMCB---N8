import os
from dataclasses import dataclass

ALLOWED_EXTENSIONS = {".pdf", ".txt", ".docx"}
ALLOWED_DIFFICULTIES = {"Dễ", "Trung bình", "Khó"}
MIN_FILE_BYTES = 1
MAX_FILE_BYTES = 5 * 1024 * 1024  # 5 MB = 5,242,880 bytes
MIN_QUESTIONS = 1
MAX_QUESTIONS = 50


@dataclass(frozen=True)
class ValidationResult:
    is_valid: bool
    error_code: str | None = None
    message: str = "OK"


def validate_input_file(
    filename: str,
    size_bytes: int,
    extracted_text: str,
    question_count: int,
    difficulty: str,
) -> ValidationResult:
    """Kiểm tra tính hợp lệ của tài liệu đầu vào và cấu hình sinh câu hỏi."""
    ext = os.path.splitext((filename or "").strip().lower())[1]          # (1)
    if not filename or ext not in ALLOWED_EXTENSIONS:                     # (2) d1: A || B
        return ValidationResult(                                          # (3)
            False,
            "INVALID_EXTENSION",
            "Định dạng file không được hỗ trợ (chỉ nhận .pdf, .txt, .docx).",
        )

    if size_bytes < MIN_FILE_BYTES or size_bytes > MAX_FILE_BYTES:        # (4) d2: C || D
        return ValidationResult(                                          # (5)
            False,
            "INVALID_FILE_SIZE",
            "Dung lượng file phải nằm trong khoảng từ 1 byte đến 5 MB.",
        )

    if extracted_text is None or not extracted_text.strip():              # (6) d3: E || F
        return ValidationResult(                                          # (7)
            False,
            "EMPTY_TEXT",
            "Không trích xuất được văn bản từ tài liệu (có thể là PDF scan chỉ có ảnh).",
        )

    if (                                                                  # (8) d4: G || H || I || J
        isinstance(question_count, bool)
        or not isinstance(question_count, int)
        or question_count < MIN_QUESTIONS
        or question_count > MAX_QUESTIONS
    ):
        return ValidationResult(                                          # (9)
            False,
            "INVALID_QUESTION_COUNT",
            "Số lượng câu hỏi phải là số nguyên từ 1 đến 50.",
        )

    if difficulty not in ALLOWED_DIFFICULTIES:                            # (10) d5: K
        return ValidationResult(                                          # (11)
            False,
            "INVALID_DIFFICULTY",
            "Độ khó không hợp lệ (chỉ nhận: Dễ, Trung bình, Khó).",
        )

    return ValidationResult(True, None, "Hợp lệ.")                        # (12)