from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Dict, Protocol
from ..core.object_pool import ObjectPool, FakeHttpClient
from ..payments.gateway import PaymentGateway, DummyGateway
from ..notifications.bridge import Notifier, SimpleNotifier, EmailChannel

class CourseRepository(Protocol):
    def save(self, course_id: str, data: dict) -> None: ...
    def get(self, course_id: str) -> dict: ...

class InMemoryCourseRepository:
    def __init__(self):
        self._db: Dict[str, dict] = {}

    def save(self, course_id: str, data: dict) -> None:
        self._db[course_id] = dict(data)

    def get(self, course_id: str) -> dict:
        return dict(self._db[course_id])

class ComponentFactory(ABC):
    @abstractmethod
    def create_course_repo(self) -> CourseRepository: ...
    @abstractmethod
    def create_payment_gateway(self) -> PaymentGateway: ...
    @abstractmethod
    def create_notifier(self) -> Notifier: ...

@dataclass
class ProductionFactory(ComponentFactory):
    """Production: pakai komponen real (di demo masih in-memory + dummy gateway)."""
    def __post_init__(self):
        self._counter = {"n": 0}
        def http_factory():
            self._counter["n"] += 1
            return FakeHttpClient(id=self._counter["n"])
        self._http_pool = ObjectPool(http_factory, max_size=2)

    def create_course_repo(self) -> CourseRepository:
        return InMemoryCourseRepository()

    def create_payment_gateway(self) -> PaymentGateway:
        return DummyGateway(pool=self._http_pool)

    def create_notifier(self) -> Notifier:
        return SimpleNotifier(channel=EmailChannel())

@dataclass
class SandboxFactory(ComponentFactory):
    """Testing: komponen ringan; tetap konsisten interface."""
    def __post_init__(self):
        self._counter = {"n": 0}
        def http_factory():
            self._counter["n"] += 1
            return FakeHttpClient(id=self._counter["n"])
        self._http_pool = ObjectPool(http_factory, max_size=1)

    def create_course_repo(self) -> CourseRepository:
        return InMemoryCourseRepository()

    def create_payment_gateway(self) -> PaymentGateway:
        return DummyGateway(pool=self._http_pool)

    def create_notifier(self) -> Notifier:
        return SimpleNotifier(channel=EmailChannel())
