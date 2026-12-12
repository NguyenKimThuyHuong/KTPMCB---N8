import os
import socket
import subprocess
import sys
import time
from pathlib import Path

import pytest
from playwright.sync_api import expect

from tests.ui.pages.quiz_page import QuizAppPage


def _find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def _wait_until_ready(port: int, timeout: float = 20.0) -> None:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=1.0):
                return
        except OSError:
            time.sleep(0.3)
    raise RuntimeError(f"Streamlit server không khởi động kịp trên cổng {port}.")


@pytest.fixture(scope="module")
def app_url():
    port = _find_free_port()
    env = os.environ.copy()
    env["APP_MODE"] = "mock"
    proc = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "streamlit",
            "run",
            "app/streamlit_app.py",
            "--server.port",
            str(port),
            "--server.headless",
            "true",
        ],
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        _wait_until_ready(port)
        yield f"http://127.0.0.1:{port}"
    finally:
        proc.terminate()
        proc.wait(timeout=10)


@pytest.fixture
def sample_txt(tmp_path: Path) -> Path:
    f = tmp_path / "bai_hoc_tong_hop.txt"
    f.write_text("Kiểm thử hộp đen gồm phân lớp tương đương và giá trị biên.", encoding="utf-8")
    return f


@pytest.fixture
def empty_txt(tmp_path: Path) -> Path:
    f = tmp_path / "rong.txt"
    f.write_text("   \n  ", encoding="utf-8")
    return f


def test_ui_01_generate_without_file_shows_error(page, app_url):
    ui = QuizAppPage(page, app_url)
    ui.open()
    ui.click_generate()
    expect(page.get_by_text("INVALID_EXTENSION:")).to_be_visible()


def test_ui_02_empty_text_file_rejected(page, app_url, empty_txt):
    ui = QuizAppPage(page, app_url)
    ui.open()
    ui.upload_file(empty_txt)
    ui.click_generate()
    expect(page.get_by_text("EMPTY_TEXT:")).to_be_visible()


def test_ui_03_generate_quiz_success_and_export_buttons(page, app_url, sample_txt):
    ui = QuizAppPage(page, app_url)
    ui.open()
    ui.upload_file(sample_txt)
    ui.set_question_count(4)
    ui.set_difficulty("Trung bình")
    ui.click_generate()
    expect(page.get_by_text("Đã tạo 4 câu hỏi.")).to_be_visible()
    expect(page.get_by_role("button", name="Tải xuống JSON")).to_be_visible()
    expect(page.get_by_role("button", name="Tải xuống Excel (.xlsx)")).to_be_visible()


def test_ui_04_submit_all_unanswered(page, app_url, sample_txt):
    ui = QuizAppPage(page, app_url)
    ui.open()
    ui.upload_file(sample_txt)
    ui.set_question_count(2)
    ui.click_generate()
    ui.click_submit()
    expect(page.get_by_text("Kết quả: 0 đúng / 0 sai / 2 chưa trả lời (tổng 2 câu).")).to_be_visible()


def test_ui_05_submit_mixed_correct_and_wrong(page, app_url, sample_txt):
    ui = QuizAppPage(page, app_url)
    ui.open()
    ui.upload_file(sample_txt)
    ui.set_question_count(2)
    ui.click_generate()
    page.locator('div[data-testid="stRadio"]').nth(0).get_by_text("A. Lựa chọn 1").click()
    page.locator('div[data-testid="stRadio"]').nth(1).get_by_text("B. Lựa chọn 2").click()
    ui.click_submit()
    expect(page.get_by_text("Kết quả: 1 đúng / 1 sai / 0 chưa trả lời (tổng 2 câu).")).to_be_visible()


def test_ui_06_study_path_only_renders_after_button_click(page, app_url, sample_txt):
    ui = QuizAppPage(page, app_url)
    ui.open()
    ui.upload_file(sample_txt)
    ui.set_question_count(2)
    ui.click_generate()
    ui.click_submit()
    expect(page.get_by_text("Ôn lại khái niệm trọng tâm và bài tập của")).to_have_count(0)
    ui.click_study_path()
    expect(page.get_by_text("Ôn lại khái niệm trọng tâm và bài tập của Chủ đề 1.")).to_be_visible()


@pytest.mark.parametrize(
    "scenario,expected_prefix",
    [
        ("RATE_LIMIT_429", "RATE_LIMIT_429:"),
        ("TIMEOUT", "TIMEOUT:"),
        ("INVALID_JSON", "INVALID_JSON:"),
        ("PARTIAL_COUNT", "COUNT_MISMATCH:"),
    ],
)
def test_ui_07_to_10_api_error_states(page, app_url, sample_txt, scenario, expected_prefix):
    ui = QuizAppPage(page, f"{app_url}/?scenario={scenario}")
    ui.open()
    ui.upload_file(sample_txt)
    ui.set_question_count(2)
    ui.click_generate()
    expect(page.get_by_text(expected_prefix)).to_be_visible(timeout=15000)