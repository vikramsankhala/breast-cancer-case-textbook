"""The Python features the case uses, each in a few lines."""

from collections.abc import Callable
from functools import wraps
from time import perf_counter
from typing import ParamSpec, TypeAlias, TypedDict, TypeVar

P = ParamSpec("P")
R = TypeVar("R")
Risk: TypeAlias = int | float  # X | Y: either type is fine


class Patient(TypedDict):  # a dict with promised keys
    name: str
    risk: Risk


def timed(func: Callable[P, R]) -> Callable[P, R]:
    """A decorator: it wraps a function and keeps its type hints."""

    @wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        start = perf_counter()
        try:
            return func(*args, **kwargs)
        finally:
            print(f"{func.__name__} took {perf_counter() - start:.1f} s")

    return wrapper


def explain(status: int) -> str:
    match status:  # structural pattern matching
        case 200:
            return "worked"
        case 401 | 403:
            return "not allowed: fix the token, do not retry"
        case 429 | 503:
            return "busy: wait, then retry"
        case _:
            return "something else: read the message"


@timed
def top(patients: list[Patient]) -> Patient:
    return max(patients, key=lambda p: p["risk"])


ward: list[Patient] = [{"name": "Asha", "risk": 0.4}, {"name": "Leela", "risk": 2.1}]
print(top(ward)["name"], explain(429), sep=" | ")
if (n := len(ward)) > 1:  # the walrus: assign and test in one step
    print(f"{n} patients, {n = }")
