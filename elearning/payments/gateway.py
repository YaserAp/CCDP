from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass
from uuid import uuid4
from ..core.object_pool import ObjectPool, FakeHttpClient

class PaymentGateway(ABC):
    @abstractmethod
    def charge(self, user_id: str, amount: int, method: str) -> str: ...

@dataclass
class DummyGateway(PaymentGateway):
    """Simulasi payment gateway eksternal.
    Menggunakan ObjectPool untuk reuse HTTP client.
    """
    pool: ObjectPool[FakeHttpClient]

    def charge(self, user_id: str, amount: int, method: str) -> str:
        if amount <= 0:
            raise ValueError("amount must be positive")

        client = self.pool.acquire()
        try:
            # Simulasi request ke gateway via client
            return f"tx_{client.id}_{uuid4().hex[:8]}"
        finally:
            self.pool.release(client)
