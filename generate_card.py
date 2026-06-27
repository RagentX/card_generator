from pathlib import Path
from playwright.sync_api import sync_playwright
import json


class CardRenderer:
    def __init__(self):
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch(headless=True)

    def close(self):
        self.browser.close()
        self.playwright.stop()

    def generate_image_from_template(
            self,
            template_name: str,
            js_params: dict,
            output_path: str,
            templates_dir: str = "templates",
            width: int = 900,
            height: int = 1200
    ):
        template_path = Path(templates_dir) / template_name

        if not template_path.exists():
            raise FileNotFoundError(f"Шаблон не найден: {template_path}")

        html_path = template_path.resolve()
        output_path = Path(output_path).resolve()

        page = self.browser.new_page(
            viewport={
                "width": width,
                "height": height,
                "device_scale_factor": 1
            }
        )

        page.add_init_script(
            f"window.__CARD_DATA__ = {json.dumps(js_params, ensure_ascii=False)};"
        )

        page.goto(f"file://{html_path}", wait_until="networkidle")
        page.wait_for_function("window.__CARD_READY__ === true")

        page.screenshot(
            path=str(output_path),
            full_page=False
        )

        page.close()

        return str(output_path)