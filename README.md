# Bracket Checker

A small Python project that uses a **stack** to check whether brackets such as `( ) [ ] { }` are balanced, and tells you exactly **where** the first problem is.

<<<<<<< HEAD
![python](https://img.shields.io/badge/python-3.8%2B-blue) ![license](https://img.shields.io/badge/license-MIT-green) ![deps](https://img.shields.io/badge/core%20library-no%20dependencies-brightgreen)
=======
![python](https://img.shields.io/badge/python-3.8%2B-blue) ![license](https://img.shields.io/badge/license-MIT-green) ![deps](https://img.shields.io/badge/dependencies-none-brightgreen)
>>>>>>> 1ed94eb3ce3cf2189dac69407904edcc5201ad08

## Features

- Hand-written `Stack` class (push, pop, peek, is_empty), no libraries needed
- Detects all three error types: **unexpected closer**, **mismatched pair**, **unclosed opener**
- Reports the exact index of the error and points to it with a caret
- Step-by-step `--trace` mode that shows the stack after every bracket (great for learning)
- Check a string, a file, or use interactive mode
<<<<<<< HEAD
- **Flask web app** (HTML/JS frontend + JSON API in one service) that animates every push/pop of the stack (step slider, play button, trace table)
- Custom bracket pairs (for example `<` `>`)
- Unit tests using only the standard library

## Web app (Flask + Gunicorn)

One Flask service serves both the frontend (`templates/` and `static/`) and the backend API (`/api/check`), so it deploys as a single Render Web Service.

```bash
pip install -r requirements.txt
python app.py                 # dev server at http://localhost:5000
gunicorn app:app              # production-style server at http://localhost:8000
```

=======
- **Streamlit web app** that animates every push/pop of the stack (step slider, play button, trace table)
- Custom bracket pairs (for example `<` `>`)
- Unit tests using only the standard library

## Web app (Streamlit)

An interactive app that shows the whole process: the input text with the current character highlighted, the stack drawn as it changes, a plain-English explanation of each step, and a full trace table.

```bash
pip install -r requirements.txt
streamlit run app.py
```

Then open http://localhost:8501.

>>>>>>> 1ed94eb3ce3cf2189dac69407904edcc5201ad08
- Pick an example from the sidebar or type your own text
- Drag the **Step** slider, or press **Play animation**
- Green = push, blue = pop, red = error

<<<<<<< HEAD
### API

`POST /api/check` with JSON `{"text": "([)]"}` returns `balanced`, `reason`, `error_index` and the list of `steps`. `GET /health` returns `{"status": "ok"}`.

### Deploy on Render (Web Service)

1. Push this repository to GitHub.
2. On https://render.com click **New +** then **Web Service** and connect the repository.
3. Use these settings (or let `render.yaml` fill them in via **Blueprint**):
   - **Runtime:** Python 3
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn app:app --bind 0.0.0.0:$PORT --workers 2 --timeout 60`
   - **Health Check Path:** `/health`
4. Click **Create Web Service**. Your app will be live at `https://<name>.onrender.com`.

Note: on the free plan the service sleeps after inactivity, so the first request can take about a minute.
=======
### Deploy it free on Streamlit Community Cloud

1. Push this repository to GitHub (public).
2. Go to https://share.streamlit.io and sign in with GitHub.
3. Click **Create app**, choose this repository, branch `main`, and main file path `app.py`.
4. Click **Deploy**. Streamlit installs `requirements.txt` automatically.
5. Copy the app URL and add it to the top of this README.
>>>>>>> 1ed94eb3ce3cf2189dac69407904edcc5201ad08

## Command-line usage

### Quick start

```bash
git clone https://github.com/<your-username>/bracket-checker.git
cd bracket-checker

python -m bracket_checker "({[]})"
```

Output:

```
BALANCED     : '({[]})'
```

### More examples

```bash
python -m bracket_checker "a(b]c"
```
```
NOT BALANCED : 'a(b]c'
  -> Mismatch at index 3: ']' closes '(' opened at index 1
  a(b]c
     ^
```

```bash
python -m bracket_checker --trace "{[()]}"
```
```
idx  char action stack
  0  {    push   {
  1  [    push   {[
  2  (    push   {[(
  3  )    pop    {[
  4  ]    pop    {
  5  }    pop    (empty)
BALANCED     : '{[()]}'
```

```bash
python -m bracket_checker --file examples/sample.txt   # check a file
python -m bracket_checker                              # interactive mode
```

The program exits with code `0` if balanced and `1` if not, so it can be used in scripts.

### Use as a library

```python
from bracket_checker import is_balanced, check

is_balanced("{[()]}")        # True
is_balanced("([)]")          # False

r = check("a((b)")
r.balanced, r.index, r.reason
# (False, 1, "Unclosed '(' opened at index 1")

is_balanced("<(a)>", {")": "(", ">": "<"})   # custom pairs -> True
```

## How it works

Brackets must close in the **reverse order** they were opened, which is exactly last-in, first-out (LIFO), so a stack is the natural fit.

```
for each character c at position i:
    if c is an opening bracket:      push (c, i)
    else if c is a closing bracket:
        if stack is empty:           ERROR  (nothing to close)
        pop top
        if top does not match c:     ERROR  (wrong type)
after the loop:
    if stack is not empty:           ERROR  (unclosed opener)
    else:                            BALANCED
```

Walk-through for `([)]`:

| Step | Char | Action | Stack (bottom to top) |
|-----:|:----:|--------|-----------------------|
| 0 | `(` | push | `(` |
| 1 | `[` | push | `( [` |
| 2 | `)` | pop `[`, which does not match `)` | **error** |

### Complexity

| | Cost |
|---|---|
| Time | **O(n)**, each character is handled once and each push/pop is O(1) |
| Space | **O(n)** worst case (e.g. `((((((`), O(1) extra for `""` |

## Project structure

```
bracket-checker/
├── bracket_checker/
│   ├── __init__.py      # public API
│   ├── __main__.py      # enables: python -m bracket_checker
│   ├── stack.py         # Stack data structure
│   ├── checker.py       # check(), is_balanced(), trace(), steps()
│   └── cli.py           # command-line interface
<<<<<<< HEAD
├── templates/
│   └── index.html       # frontend page
├── static/
│   ├── app.js           # frontend logic (calls /api/check)
│   └── style.css
├── app.py               # Flask app: serves frontend + API
├── requirements.txt     # flask, gunicorn
├── render.yaml          # Render blueprint (optional)
├── Procfile             # start command
├── .python-version
├── tests/
│   ├── test_checker.py
│   └── test_app.py
=======
├── .streamlit/
│   └── config.toml      # Streamlit theme/settings
├── app.py               # Streamlit web app
├── requirements.txt     # streamlit
├── tests/
│   └── test_checker.py
>>>>>>> 1ed94eb3ce3cf2189dac69407904edcc5201ad08
├── examples/
│   └── sample.txt
├── README.md
├── LICENSE
└── .gitignore
```

## Running the tests

```bash
python -m unittest discover -v
```

## Limitations and ideas for improvement

- Brackets inside string literals or comments (like `"("` in code) are counted as real brackets; a future version could skip them.
- Package for PyPI with `pyproject.toml`.
- Add GitHub Actions to run the tests on every push.

## Author

**Iman Sinha**, BTech CSE. Built as a Data Structures and Algorithms mini project.

## License

MIT, see [LICENSE](LICENSE).
