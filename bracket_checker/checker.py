"""Core logic: check whether brackets in a string are balanced using a stack."""

from dataclasses import dataclass
from typing import Optional

from .stack import Stack

DEFAULT_PAIRS = {")": "(", "]": "[", "}": "{"}


@dataclass(frozen=True)
class Result:
    """Outcome of a check.

    balanced -- True if every bracket is correctly matched.
    index    -- 0-based position of the first problem (None if balanced).
    char     -- the offending character (None if balanced).
    reason   -- human-readable explanation.
    """

    balanced: bool
    index: Optional[int] = None
    char: Optional[str] = None
    reason: str = "Brackets are balanced"

    def __bool__(self):
        return self.balanced


def check(text, pairs=None):
    """Check `text` and report the first error found.

    Algorithm (O(n) time, O(n) worst-case space):
      1. Scan left to right.
      2. Opening bracket  -> push (bracket, position) on the stack.
      3. Closing bracket  -> stack empty? error (nothing to close).
                             top does not match? error (wrong type).
                             otherwise pop.
      4. After the scan, a non-empty stack means unclosed brackets.
    Characters that are not brackets are ignored.
    """
    pairs = pairs or DEFAULT_PAIRS
    openers = set(pairs.values())
    stack = Stack()

    for i, ch in enumerate(text):
        if ch in openers:
            stack.push((ch, i))
        elif ch in pairs:
            if stack.is_empty():
                return Result(False, i, ch, f"Unexpected closing '{ch}' at index {i}: nothing to close")
            top, top_i = stack.pop()
            if top != pairs[ch]:
                return Result(
                    False, i, ch,
                    f"Mismatch at index {i}: '{ch}' closes '{top}' opened at index {top_i}",
                )

    if not stack.is_empty():
        top, top_i = stack.peek()
        return Result(False, top_i, top, f"Unclosed '{top}' opened at index {top_i}")
    return Result(True)


def is_balanced(text, pairs=None):
    """Return True if all brackets in `text` are balanced."""
    return check(text, pairs).balanced


def trace(text, pairs=None):
    """Yield (index, char, action, stack_contents) for each bracket - handy for learning/demos."""
    pairs = pairs or DEFAULT_PAIRS
    openers = set(pairs.values())
    stack = Stack()
    for i, ch in enumerate(text):
        if ch in openers:
            stack.push(ch)
            yield i, ch, "push", list(stack._items)
        elif ch in pairs:
            if stack.is_empty() or stack.peek() != pairs[ch]:
                yield i, ch, "ERROR", list(stack._items)
                return
            stack.pop()
            yield i, ch, "pop", list(stack._items)


@dataclass(frozen=True)
class Step:
    """One step of the algorithm, used by the Streamlit app to show the process.

    index   -- position in the text (None for the start step)
    char    -- character being processed (None for start/end)
    action  -- 'start', 'push', 'pop', 'skip', 'error' or 'done'
    stack   -- snapshot of the stack AFTER this step: tuple of (bracket, index)
    message -- plain-English explanation of what happened
    """

    index: Optional[int]
    char: Optional[str]
    action: str
    stack: tuple
    message: str


def steps(text, pairs=None):
    """Return the full list of Steps for `text` (stops at the first error)."""
    pairs = pairs or DEFAULT_PAIRS
    openers = set(pairs.values())
    stack = Stack()
    out = [Step(None, None, "start", (), "Start with an empty stack.")]

    def snap():
        return tuple(stack._items)

    for i, ch in enumerate(text):
        if ch in openers:
            stack.push((ch, i))
            out.append(Step(i, ch, "push", snap(), f"'{ch}' is an opening bracket, so push it onto the stack."))
        elif ch in pairs:
            if stack.is_empty():
                out.append(Step(i, ch, "error", snap(),
                                f"'{ch}' is a closing bracket but the stack is empty: nothing to close."))
                return out
            top, top_i = stack.pop()
            if top != pairs[ch]:
                out.append(Step(i, ch, "error", snap(),
                                f"'{ch}' needs '{pairs[ch]}' on top, but the top was '{top}' (index {top_i}): mismatch."))
                return out
            out.append(Step(i, ch, "pop", snap(),
                            f"'{ch}' is a closing bracket and the top '{top}' matches, so pop it."))
        else:
            out.append(Step(i, ch, "skip", snap(), f"{ch!r} is not a bracket, so ignore it."))

    if not stack.is_empty():
        top, top_i = stack.peek()
        out.append(Step(None, None, "error", snap(),
                        f"End of input but the stack is not empty: '{top}' at index {top_i} was never closed."))
    else:
        out.append(Step(None, None, "done", snap(), "End of input and the stack is empty: balanced!"))
    return out
