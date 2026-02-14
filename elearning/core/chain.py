from __future__ import annotations
from dataclasses import dataclass
from typing import Optional

@dataclass
class EnrollmentContext:
    user_id: str
    course_id: str
    price: int
    payment_method: str
    transaction_id: str | None = None
    enrolled: bool = False

class BaseHandler:
    def __init__(self):
        self._next: Optional["BaseHandler"] = None

    def set_next(self, nxt: "BaseHandler") -> "BaseHandler":
        self._next = nxt
        return nxt

    def handle(self, ctx: EnrollmentContext) -> EnrollmentContext:
        return self._pass(ctx)

    def _pass(self, ctx: EnrollmentContext) -> EnrollmentContext:
        if self._next:
            return self._next.handle(ctx)
        return ctx
