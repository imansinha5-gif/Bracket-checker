"""Bracket Checker - Flask web app (frontend + backend in one service).

Run locally (dev):      python app.py
Run like production:    gunicorn app:app
Render start command:   gunicorn app:app
"""

import os

from flask import Flask, jsonify, render_template, request

from bracket_checker import check, steps

MAX_LEN = 2000  # keep the step-by-step trace small enough to render

EXAMPLES = {
    "Balanced: ({[]})": "({[]})",
    "Balanced: code snippet": "def f(d): return {k: [x*(y+1) for x in d] for k, y in d.items()}",
    "Mismatch: ([)]": "([)]",
    "Unexpected closer: ())": "())",
    "Unclosed opener: ((x)": "((x)",
    "Empty stack at start: }{": "}{",
}

app = Flask(__name__)


@app.get("/")
def index():
    return render_template("index.html", examples=EXAMPLES, max_len=MAX_LEN)


@app.get("/health")
def health():
    """Used by Render as the health check path."""
    return jsonify(status="ok")


@app.post("/api/check")
def api_check():
    data = request.get_json(silent=True) or {}
    text = data.get("text", "")
    if not isinstance(text, str):
        return jsonify(error="'text' must be a string"), 400
    if len(text) > MAX_LEN:
        return jsonify(error=f"Input too long (max {MAX_LEN} characters)"), 413

    result = check(text)
    all_steps = steps(text)
    return jsonify(
        balanced=result.balanced,
        reason=result.reason,
        error_index=result.index,
        steps=[
            {
                "index": s.index,
                "char": s.char,
                "action": s.action,
                "stack": [[b, i] for b, i in s.stack],
                "message": s.message,
            }
            for s in all_steps
        ],
    )


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=os.environ.get("FLASK_DEBUG") == "1")
