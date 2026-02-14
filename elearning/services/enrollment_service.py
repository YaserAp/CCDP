from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, Set
from ..core.abstract_factory import ComponentFactory
from ..core.chain import EnrollmentContext
from ..core.enrollment_chain_handlers import ValidateHandler, PaymentHandler, EnrollHandler, NotifyHandler

@dataclass
class EnrollmentService:
    factory: ComponentFactory
    enrollments: Dict[str, Set[str]] = field(default_factory=dict)
    completed: Dict[str, Set[str]] = field(default_factory=dict)

    def is_enrolled(self, user_id: str, course_id: str) -> bool:
        return course_id in self.enrollments.get(user_id, set())

    def enroll(self, user_id: str, course_id: str, price: int, payment_method: str) -> EnrollmentContext:
        gateway = self.factory.create_payment_gateway()
        notifier = self.factory.create_notifier()

        v = ValidateHandler(self.completed)
        p = PaymentHandler(gateway)
        e = EnrollHandler(self.enrollments)
        n = NotifyHandler(notifier)

        v.set_next(p).set_next(e).set_next(n)

        ctx = EnrollmentContext(user_id=user_id, course_id=course_id, price=price, payment_method=payment_method)
        return v.handle(ctx)
