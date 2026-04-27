# VerifAI

A Python-based testing tool powered by a Large Language Model (LLM) for autonomous browser automation using Gherkin test cases.

VerifAI interprets natural-language Gherkin steps and uses an LLM (such as Gemini 2.0 Flash) alongside vision capabilities to understand the current browser state. It then dynamically generates Playwright automation code to interact with the webpage, executing the steps without needing manual selector configuration.

## Features

- **Gherkin Test Input**: Write tests in plain English using BDD-style Given/When/Then scenarios.
- **Vision-Powered Automation**: Takes screenshots of the browser and uses an LLM to "see" and interact with the page.
- **Chromium Browser Automation**: Powered by [Playwright](https://playwright.dev/python/) for reliable and fast interactions.
- **LLM Integration**: Supports Google Gemini (default) and OpenAI models.
- **Step Caching (SQLite)**: Saves previously generated actions to a local SQLite database (`step_cache.db`) to speed up subsequent test runs and save on API costs.
- **Result Dashboard (Flask)**: A local web interface to view test results, step outcomes, and captured screenshots.
- **Environment & Secret Management**: Securely handles credentials and API keys via `.env` files.

## Prerequisites

- Python 3.8 or higher
- Chrome / Chromium (Playwright will handle this)
- API Key for your LLM of choice (Google Gemini or OpenAI)

## Installation & Setup

1. **Clone the repository** (if you haven't already):
   ```bash
   git clone https://github.com/Bluicie/VerifAI
   cd VerifAI
   ```

2. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Install Playwright browsers**:
   ```bash
   playwright install chromium
   ```

4. **Configure Environment Variables**:
   Copy the example environment file:
   ```bash
   cp .env.example .env
   ```
   Open the `.env` file and provide your `GEMINI_API_KEY` (or `OPENAI_API_KEY`). You can also configure user passwords here (e.g., `USER_USER1_PASSWORD=your_password`).

5. **Adjust Configuration**:
   Edit `config.yaml` to specify your base URLs, login URLs, and the chosen LLM provider/model.

## Usage

### 1. Writing Tests

Create feature files in the `features/` directory using Gherkin syntax. For example, `features/example.feature`:

```gherkin
Feature: Example login test

  Scenario: Successful login
    Given I am on the login page
    And I accept the cookie message
    When I click on <Login>
    And I login as "User1"
    Then I should see the dashboard
```

### 2. Running Tests

Execute the tests by running `main.py`. This script will parse the Gherkin files, launch the Playwright browser, capture screenshots, query the LLM for actions, and record the results.

```bash
python main.py
```
*(By default, `main.py` is configured to run `features/example.feature`. You can modify `main.py` or extend it to accept CLI arguments in the future.)*

### 3. Viewing Results (Dashboard)

Start the local Flask dashboard to review test execution history, step details, and screenshots:

```bash
python dashboard.py
```
Navigate your browser to `http://127.0.0.1:5000` to access the dashboard.

## Project Structure

- `main.py`: The primary entry point for executing tests. Coordinates the parser, browser controller, and LLM client.
- `browser_controller.py`: Manages the Playwright browser session, taking screenshots and executing generated Python code.
- `llm_client.py`: Handles communication with the configured LLM API.
- `gherkin_parser.py`: Parses `.feature` files into actionable step lists.
- `step_cache.py` / `step_cache.db`: SQLite-based caching system for LLM-generated actions.
- `dashboard.py` / `dashboard_db.py`: The Flask web server and SQLite backend for test result visualization.
- `config.yaml`: Global configuration for URLs, prompts, user lists, and LLM settings.
- `features/`: Directory containing your Gherkin test scenarios.
- `screenshots/`: Automatically generated screenshots from test executions.
