# Only one set of imports and app initialization
from flask import Flask, render_template_string, request, send_from_directory, redirect, url_for
from dashboard_db import get_test_runs, get_test_steps, delete_test_run
import os

app = Flask(__name__)

# Route to delete a test run
@app.route('/delete/<run_id>', methods=['POST'])
def delete_run(run_id):
    delete_test_run(run_id)
    return redirect(url_for('index'))
# List all test runs
@app.route('/')
def index():
    runs = get_test_runs()
    return render_template_string('''
<h1>VerifAI Test Runs</h1>
<table border="1">
    <tr><th>Run ID</th><th>Date</th><th>Testcase</th><th>Details</th><th>Delete</th></tr>
    {% for run_id, timestamp, testcase in runs %}
    <tr>
        <td>{{ run_id }}</td>
        <td>{{ timestamp }}</td>
        <td>{{ testcase }}</td>
        <td><a href="/run/{{ run_id }}">View</a></td>
        <td>
            <form method="POST" action="/delete/{{ run_id }}" style="display:inline;">
                <button type="submit" onclick="return confirm('Delete this test run?')">Delete</button>
            </form>
        </td>
    </tr>
    {% endfor %}
</table>
''', runs=runs)

    # Removed stray HTML outside the triple-quoted string

    # Route to delete a test run
    @app.route('/delete/<run_id>', methods=['POST'])
    def delete_run(run_id):
        from dashboard_db import delete_test_run
        delete_test_run(run_id)
        return ('', 204)
# Show details for a specific test run
@app.route('/run/<run_id>')
def run_details(run_id):
    steps = get_test_steps(run_id)
    return render_template_string('''
        <h1>Test Run: {{ run_id }}</h1>
        <a href="/">Back to all runs</a>
        <table border="1">
            <tr><th>Step</th><th>Result</th><th>Screenshot</th></tr>
            {% for step, result, screenshot in steps %}
            <tr>
                <td>{{ step }}</td>
                <td>{{ result }}</td>
                <td>
                    {% if screenshot %}
                        <img src="/screenshot/{{ screenshot }}" width="300" />
                    {% else %}
                        No screenshot
                    {% endif %}
                </td>
            </tr>
            {% endfor %}
        </table>
    ''', run_id=run_id, steps=steps)


# Serve screenshot files using relative path
@app.route('/screenshot/<path:filename>')
def serve_screenshot(filename):
    base_dir = os.path.join(os.path.dirname(__file__), 'screenshots')
    return send_from_directory(base_dir, filename)

if __name__ == '__main__':
    app.run(debug=True)
