# Automates Chromium browser using Playwright

from playwright.sync_api import sync_playwright

class BrowserController:
    def get_dom(self):
        """Extract the current DOM as HTML string."""
        return self.page.content()

    def capture_state(self):
        """Capture the current page state as a base64 encoded screenshot."""
        import base64
        screenshot_bytes = self.page.screenshot(type='jpeg', quality=50)
        return base64.b64encode(screenshot_bytes).decode('utf-8')
    def __init__(self, run_id=None):
        import datetime
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch(headless=False)
        self.page = self.browser.new_page()
        if run_id is None:
            run_id = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
        self.run_id = run_id

    def execute(self, action, step_name=None, default_url=None):
        """
        Extracts and executes Playwright Python commands from LLM output, including code blocks.
        """
        import re, os, logging
        logging.basicConfig(level=logging.INFO)
        logger = logging.getLogger("BrowserController")
        logger.info(f"LLM returned action: {action}")
        result = f"Executed: {action}"

        # Remove code block markers if present
        code = action
        code = re.sub(r"```python|```", "", code, flags=re.IGNORECASE).strip()

        if not code:
            logger.warning(f"No code to execute for step '{step_name}'. LLM output was empty or invalid.")
            result += " | No code to execute"

        navigation_executed = False
        lines = []
        for raw_line in code.splitlines():
            # Remove code block markers and comments
            line = raw_line.strip()
            if line.startswith('```') or line.startswith('#') or not line:
                continue
            # Remove 'await' from start of line
            if line.startswith('await '):
                line = line[len('await '):]
            # Remove explanations like 'Playwright Python command:'
            if line.lower().startswith('playwright python command'):
                continue
            # Remove assignment lines (e.g., dashboard_title = ...)
            if '=' in line and 'page.' in line:
                continue
            # Remove assert lines
            if line.strip().startswith('assert '):
                continue
            # Split multiple commands per line
            for part in line.split(';'):
                part = part.strip()
                if part:
                    lines.append(part)

        executed_any = False
        for line in lines:
            logger.info(f"Executing line: {line}")
            # Navigation
            match = re.match(r"page\.goto\(['\"]([^'\"]+)['\"]\)", line)
            if match:
                url = match.group(1)
                self.page.goto(url)
                result += f" | Navigated to: {url}"
                navigation_executed = True
                executed_any = True
                continue
            # Click
            match = re.match(r"page\.click\(['\"]([^'\"]+)['\"]\)", line)
            if match:
                selector = match.group(1)
                self.page.click(selector)
                result += f" | Clicked: {selector}"
                executed_any = True
                continue
            # Fill
            match = re.match(r"page\.fill\(['\"]([^'\"]+)['\"], ['\"]([^'\"]+)['\"]\)", line)
            if match:
                selector, value = match.group(1), match.group(2)
                self.page.fill(selector, value)
                result += f" | Filled: {selector} with {value}"
                executed_any = True
                continue
            # Unsupported commands (e.g., locator, assert, etc.)
            if re.match(r"page\.locator|assert", line):
                logger.warning(f"Skipping unsupported command: {line}")
                continue
            # Add more Playwright actions as needed

        if not executed_any:
            logger.warning(f"No valid Playwright commands executed for step '{step_name}'. LLM output: {action}")

        # If no navigation occurred and default_url is provided, navigate to it
        if not navigation_executed and default_url:
            self.page.goto(default_url)
            result += f" | Navigated to default: {default_url}"

        # Screenshot capture
        screenshot_dir = os.path.join("screenshots", self.run_id)
        os.makedirs(screenshot_dir, exist_ok=True)
        if step_name:
            safe_name = re.sub(r'[^a-zA-Z0-9_\-]', '_', step_name)[:50]
            filename = f"{safe_name}.png"
        else:
            filename = "step.png"
        path = os.path.join(screenshot_dir, filename)
        self.page.screenshot(path=path)
        result += f" | Screenshot: {path}"
        return result

    def close(self):
        self.browser.close()
        self.playwright.stop()
