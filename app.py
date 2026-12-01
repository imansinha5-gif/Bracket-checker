"""Bracket Checker - Streamlit web app.

Run locally:   streamlit run app.py
Shows, step by step, how a stack is used to check balanced brackets.
"""

import html
import time

import streamlit as st

from bracket_checker import check, steps

st.set_page_config(page_title="Bracket Checker (Stack)", page_icon="🧮", layout="wide")

EXAMPLES = {
    "Balanced: ({[]})": "({[]})",
    "Balanced: code snippet": "def f(d): return {k: [x*(y+1) for x in d] for k, y in d.items()}",
    "Mismatch: ([)]": "([)]",
    "Unexpected closer: ())": "())",
    "Unclosed opener: ((x)": "((x)",
    "Empty stack at start: }{": "}{",
}

COLORS = {"push": "#16a34a", "pop": "#2563eb", "skip": "#9ca3af", "error": "#dc2626", "done": "#16a34a", "start": "#6b7280"}


def render_text(text, step):
    """Show the input with processed chars dimmed and the current char highlighted."""
    cur = step.index
    parts = []
    for i, ch in enumerate(text):
        c = html.escape(ch if ch != " " else "\u00a0")
        if cur is not None and i == cur:
            bg = COLORS[step.action]
            parts.append(f'<span style="background:{bg};color:white;padding:2px 5px;border-radius:4px;font-weight:700">{c}</span>')
        elif cur is not None and i < cur:
            parts.append(f'<span style="color:#9ca3af;padding:2px 1px">{c}</span>')
        else:
            parts.append(f'<span style="padding:2px 1px">{c}</span>')
    return '<div style="font-family:monospace;font-size:1.4rem;line-height:2.2;word-break:break-all">' + "".join(parts) + "</div>"


def render_stack(stack):
    """Vertical stack drawing, top of the stack first."""
    box = ("border:2px solid #1e3a8a;background:#dbeafe;border-radius:6px;padding:6px 0;margin:3px 0;"
           "font-family:monospace;font-size:1.3rem;text-align:center;font-weight:700")
    if not stack:
        body = '<div style="color:#9ca3af;text-align:center;padding:10px 0;font-style:italic">(empty)</div>'
    else:
        body = ""
        for k, (b, idx) in enumerate(reversed(stack)):
            tag = ' <span style="font-size:.7rem;color:#b91c1c">&larr; top</span>' if k == 0 else ""
            body += f'<div style="{box}">{html.escape(b)}<span style="font-size:.7rem;color:#475569;font-weight:400"> (idx {idx})</span>{tag}</div>'
    return ('<div style="width:230px;border:3px solid #111;border-top:none;padding:6px 8px;min-height:90px;'
            f'display:flex;flex-direction:column;justify-content:flex-end">{body}</div>')


st.title("🧮 Bracket Checker using a Stack")
st.caption("Checks whether brackets `( ) [ ] { }` are balanced and shows every push/pop of the stack.")

with st.sidebar:
    st.header("Try an example")
    choice = st.selectbox("Pick one", ["(type your own)"] + list(EXAMPLES))
    st.markdown("---")
    st.markdown("**Rules**\n- Opening bracket → **push**\n- Closing bracket → **pop** and compare\n- Other characters → ignored\n- End: stack must be **empty**")
    speed = st.slider("Animation speed (seconds / step)", 0.2, 2.0, 0.8, 0.1)

default = EXAMPLES.get(choice, "{[()]}")
text = st.text_input("Enter text containing brackets", value=default, key=f"text_{choice}")

result = check(text)
all_steps = steps(text)

if result:
    st.success("✅ BALANCED: every bracket is matched in the correct order.")
else:
    st.error(f"❌ NOT BALANCED: {result.reason}")
    st.code(f"{text}\n{' ' * result.index}^", language=None)

st.subheader("Step-by-step process")
n = len(all_steps) - 1
ctrl1, ctrl2 = st.columns([3, 1])
with ctrl1:
    step_no = st.slider("Step", 0, n, n if n else 0, key=f"slider_{choice}_{text}") if n else 0
with ctrl2:
    play = st.button("▶ Play animation")

view = st.empty()


def show(k):
    s = all_steps[k]
    with view.container():
        st.markdown(render_text(text, s), unsafe_allow_html=True)
        left, right = st.columns([2, 1])
        with left:
            label = f"Step {k} of {n}: {s.action.upper()}"
            (st.error if s.action == "error" else st.success if s.action == "done" else st.info)(f"**{label}**\n\n{s.message}")
        with right:
            st.markdown("**Stack** (top is the last pushed)")
            st.markdown(render_stack(s.stack), unsafe_allow_html=True)


if play and n:
    for k in range(n + 1):
        show(k)
        time.sleep(speed)
else:
    show(step_no)

with st.expander("📋 Full trace table"):
    st.dataframe(
        [{"Step": k, "Index": "" if s.index is None else str(s.index), "Char": s.char or "", "Action": s.action.upper(),
          "Stack after step": "".join(b for b, _ in s.stack) or "(empty)", "Explanation": s.message}
         for k, s in enumerate(all_steps)],
        hide_index=True,
    )

with st.expander("🧠 Algorithm and complexity"):
    st.code(
        "for each character c at position i:\n"
        "    if c is an opening bracket:     push (c, i)\n"
        "    else if c is a closing bracket:\n"
        "        if stack is empty:          ERROR (nothing to close)\n"
        "        pop top\n"
        "        if top does not match c:    ERROR (mismatch)\n"
        "after the loop:\n"
        "    if stack is not empty:          ERROR (unclosed opener)\n"
        "    else:                           BALANCED",
        language="text",
    )
    st.markdown("**Time:** O(n)  |  **Space:** O(n) worst case (e.g. `((((`)  |  Each push/pop is O(1).")
