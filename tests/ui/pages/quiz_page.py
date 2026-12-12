from pathlib import Path
from playwright.sync_api import Page, expect


class QuizAppPage:
    def __init__(self, page: Page, base_url: str):
        self.page = page
        self.base_url = base_url

    def open(self) -> None:
        self.page.goto(self.base_url, wait_until="domcontentloaded")
        expect(
            self.page.get_by_role("heading", name="Trợ Lý Trắc Nghiệm AI Từ Tài Liệu")
        ).to_be_visible(timeout=15000)

    def _choose_selectbox(self, container_testid: str, label: str, option_text: str) -> None:
        container = self.page.locator(f'[data-testid="{container_testid}"]')
        container.get_by_label(label).click()
        self.page.get_by_role("option", name=option_text, exact=True).click()

    def select_mock_scenario(self, scenario: str) -> None:
        self._choose_selectbox("stSidebar", "Kịch bản giả lập (APP_MODE=mock)", scenario)

    def upload_file(self, file_path: Path) -> None:
        self.page.locator('input[type="file"]').set_input_files(str(file_path))

    def set_question_count(self, value: int) -> None:
        spin = self.page.get_by_label("Số lượng câu hỏi (1–50)")
        spin.fill(str(value))
        spin.press("Enter")

    def set_difficulty(self, label: str) -> None:
        self._choose_selectbox("stMain", "Độ khó", label)

    def click_generate(self) -> None:
        self.page.get_by_role("button", name="Tạo bài kiểm tra").click()

    def click_submit(self) -> None:
        self.page.get_by_role("button", name="Nộp bài & Chấm điểm").click()

    def click_study_path(self) -> None:
        self.page.get_by_role("button", name="Tạo lộ trình ôn tập cho chủ đề yếu").click()