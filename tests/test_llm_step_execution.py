import pytest
from unittest.mock import MagicMock
from browser_controller import BrowserController

def test_llm_step_execution(monkeypatch):
    # Mock Playwright page
    mock_page = MagicMock()
    mock_browser = MagicMock()
    mock_playwright = MagicMock()
    mock_playwright.chromium.launch.return_value = mock_browser
    mock_browser.new_page.return_value = mock_page

    # Patch sync_playwright to return our mock
    monkeypatch.setattr('browser_controller.sync_playwright', MagicMock(return_value=mock_playwright))

    # Create controller
    controller = BrowserController(run_id='test_run')
    controller.page = mock_page

    # LLM output: Playwright command
    action = "page.goto('https://example.com')"
    result = controller.execute(action, step_name='Go to example', default_url=None)

    # Assert page.goto was called
    mock_page.goto.assert_called_with('https://example.com')
    assert "Navigated to: https://example.com" in result
    assert "Screenshot: " in result
