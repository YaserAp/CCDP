from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass

class DeliveryChannel(ABC):
    @abstractmethod
    def send(self, to: str, message: str) -> None: ...

class EmailChannel(DeliveryChannel):
    def send(self, to: str, message: str) -> None:
        print(f"[EMAIL] to={to} :: {message}")

class SMSChannel(DeliveryChannel):
    def send(self, to: str, message: str) -> None:
        print(f"[SMS] to={to} :: {message}")

class PushChannel(DeliveryChannel):
    def send(self, to: str, message: str) -> None:
        print(f"[PUSH] to={to} :: {message}")

@dataclass
class Notifier(ABC):
    channel: DeliveryChannel
    @abstractmethod
    def notify(self, to: str, subject: str, body: str) -> None: ...

@dataclass
class SimpleNotifier(Notifier):
    def notify(self, to: str, subject: str, body: str) -> None:
        self.channel.send(to, f"{subject}: {body}")

@dataclass
class CourseNotifier(Notifier):
    """Contoh notifier khusus domain course."""
    course_id: str = "UNKNOWN"
    def notify(self, to: str, subject: str, body: str) -> None:
        msg = f"[Course {self.course_id}] {subject}: {body}"
        self.channel.send(to, msg)
