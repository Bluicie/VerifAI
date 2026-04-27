# Entry point for VerifAI LLM-powered browser testing tool
from gherkin_parser import parse_gherkin
from llm_client import get_step_action
from browser_controller import BrowserController
from step_cache import StepCache
from config_loader import load_config
from dashboard_db import add_test_run, add_test_step
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

def extract_username(step):
    import re
    match = re.search(r'login as "([^"]+)"', step, re.IGNORECASE)
    if match:
        return match.group(1)
    return None

def get_password_for_user(config, username):
    # Try to get password from environment variable first
    # Format: USER_{USERNAME}_PASSWORD (e.g., USER_USER1_PASSWORD)
    env_var_name = f"USER_{username.upper()}_PASSWORD"
    password = os.getenv(env_var_name)
    if password:
        return password
        
    # Fallback to config file (legacy/insecure)
    for user in config.get('logins', []):
        if user['username'].lower() == username.lower():
            return user.get('password')
    return None

def run_tests(gherkin_file):
    steps = parse_gherkin(gherkin_file)
    cache = StepCache()
    import datetime
    timestamp = datetime.datetime.now().isoformat()
    # Convert timestamp to HEX
    ts_int = int(datetime.datetime.now().timestamp())
    run_id = hex(ts_int)[2:]
    browser = BrowserController(run_id=run_id)
    # Store testcase info (feature file name)
    testcase = os.path.basename(gherkin_file)
    add_test_run(run_id, timestamp, testcase)
    config = load_config()
    results = []
    current_user = None
    current_password = None
    for i, step in enumerate(steps):
        username = extract_username(step)
        if username:
            current_user = username
            current_password = get_password_for_user(config, username)

        # Capture state (screenshot) for the LLM
        image_base64 = browser.capture_state()
        
        # Instantiate LLMClient with config
        from llm_client import LLMClient
        llm_client = LLMClient(config)

        prompt_template = config.get('prompt_template')
        if current_user and current_password:
            cache_key = f"{step}|{current_user}"
            action = cache.get(cache_key)
            if not action:
                credentials = f"Username: {current_user}\nPassword: {current_password}"
                prompt = prompt_template.format(step=step, credentials=credentials)
                action = llm_client.get_step_action(prompt, image_base64)
                cache.set(cache_key, action)
        else:
            action = cache.get(step)
            if not action:
                prompt = prompt_template.format(step=step, credentials="")
                action = llm_client.get_step_action(prompt, image_base64)
                cache.set(step, action)

        # For the first step, pass default_url to ensure navigation if missing
        default_url = config.get('urls', {}).get('login') if i == 0 else None
        result = browser.execute(action, step_name=step, default_url=default_url)
        # Extract screenshot path from result string and make it relative for dashboard
        screenshot_path = None
        if "Screenshot: " in result:
            abs_path = result.split("Screenshot: ")[-1].strip()
            rel_path = os.path.relpath(abs_path, os.path.join(os.path.dirname(__file__), 'screenshots'))
            screenshot_path = rel_path.replace('\\', '/')
        add_test_step(run_id, step, result, screenshot_path)
        results.append((step, result))
    browser.close()
    return results

if __name__ == "__main__":
    # Example usage
    results = run_tests("features/example.feature")
    print(results)
