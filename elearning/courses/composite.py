from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import List

class ContentComponent(ABC):
    @abstractmethod
    def duration_minutes(self) -> int: ...

    @abstractmethod
    def outline(self, indent: int = 0) -> str: ...

@dataclass
class Lesson(ContentComponent):
    title: str
    minutes: int

    def duration_minutes(self) -> int:
        return self.minutes

    def outline(self, indent: int = 0) -> str:
        return "  " * indent + f"- Lesson: {self.title} ({self.minutes}m)"

@dataclass
class Section(ContentComponent):
    title: str
    children: List[ContentComponent] = field(default_factory=list)

    def add(self, component: ContentComponent) -> None:
        self.children.append(component)

    def duration_minutes(self) -> int:
        return sum(c.duration_minutes() for c in self.children)

    def outline(self, indent: int = 0) -> str:
        lines = ["  " * indent + f"* Section: {self.title}"]
        for c in self.children:
            lines.append(c.outline(indent + 1))
        return "\n".join(lines)
