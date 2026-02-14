from __future__ import annotations
from dataclasses import dataclass
from .chain import BaseHandler, EnrollmentContext
from ..payments.gateway import PaymentGateway
from ..notifications.bridge import Notifier

@dataclass
class ValidateHandler(BaseHandler):
    completed_courses: dict[str, set[str]]

    def __post_init__(self):
        super().__init__()

    def handle(self, ctx: EnrollmentContext) -> EnrollmentContext:
        if ctx.price < 0:
            raise ValueError("price invalid")
        # tempat validasi prerequisite (demo: lolos)
        return self._pass(ctx)

@dataclass
class PaymentHandler(BaseHandler):
    gateway: PaymentGateway
    def __post_init__(self):
        super().__init__()

    def handle(self, ctx: EnrollmentContext) -> EnrollmentContext:
        ctx.transaction_id = self.gateway.charge(ctx.user_id, ctx.price, ctx.payment_method)
        return self._pass(ctx)

@dataclass
class EnrollHandler(BaseHandler):
    enrollments: dict[str, set[str]]
    def __post_init__(self):
        super().__init__()

    def handle(self, ctx: EnrollmentContext) -> EnrollmentContext:
        self.enrollments.setdefault(ctx.user_id, set()).add(ctx.course_id)
        ctx.enrolled = True
        return self._pass(ctx)

@dataclass
class NotifyHandler(BaseHandler):
    notifier: Notifier
    def __post_init__(self):
        super().__init__()

    def handle(self, ctx: EnrollmentContext) -> EnrollmentContext:
        if ctx.enrolled:
            self.notifier.notify(
                to=ctx.user_id,
                subject="Enrollment Success",
                body=f"course={ctx.course_id}, tx={ctx.transaction_id}"
            )
        return self._pass(ctx)
