from __future__ import annotations
from dataclasses import dataclass
from queue import SimpleQueue
from threading import Lock
from typing import Callable, Generic, TypeVar

T = TypeVar("T")

class ObjectPool(Generic[T]):
    """Object Pool generic untuk reuse objek mahal (contoh: HTTP client/payment gateway session)."""

    def __init__(self, factory: Callable[[], T], max_size: int = 8):
        self._factory = factory
        self._max_size = max_size
        self._pool: SimpleQueue[T] = SimpleQueue()
        self._size = 0
        self._lock = Lock()

    def acquire(self) -> T:
        try:
            return self._pool.get_nowait()
        except Exception:
            with self._lock:
                if self._size < self._max_size:
                    self._size += 1
                    return self._factory()
            # pool habis -> buat sementara (tidak dihitung size)
            return self._factory()

    def release(self, obj: T) -> None:
        try:
            self._pool.put_nowait(obj)
        except Exception:
            pass

@dataclass
class FakeHttpClient:
    """Simulasi HTTP client (misal requests.Session)."""
    id: int
    open: bool = True

    def close(self) -> None:
        self.open = False
