from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import List

class Command(ABC):
    @abstractmethod
    def execute(self) -> None: ...
    def undo(self) -> None:
        pass

@dataclass
class CommandInvoker:
    history: List[Command] = field(default_factory=list)

    def run(self, cmd: Command) -> None:
        cmd.execute()
        self.history.append(cmd)

    def rollback_last(self) -> None:
        if not self.history:
            return
        cmd = self.history.pop()
        cmd.undo()
