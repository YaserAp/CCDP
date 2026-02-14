from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, List, Protocol

class Participant(Protocol):
    user_id: str
    def receive(self, course_id: str, frm: str, message: str) -> None: ...

@dataclass
class DiscussionRoom:
    course_id: str
    members: Dict[str, Participant] = field(default_factory=dict)
    logs: List[str] = field(default_factory=list)

    def join(self, user: Participant) -> None:
        self.members[user.user_id] = user

    def broadcast(self, frm: str, message: str) -> None:
        self.logs.append(f"[{self.course_id}] {frm}: {message}")
        for uid, m in self.members.items():
            if uid != frm:
                m.receive(self.course_id, frm, message)

@dataclass
class ForumMediator:
    rooms: Dict[str, DiscussionRoom] = field(default_factory=dict)

    def room(self, course_id: str) -> DiscussionRoom:
        if course_id not in self.rooms:
            self.rooms[course_id] = DiscussionRoom(course_id)
        return self.rooms[course_id]

@dataclass
class ForumUser:
    user_id: str
    mediator: ForumMediator
    inbox: List[str] = field(default_factory=list)

    def join_course_room(self, course_id: str) -> None:
        self.mediator.room(course_id).join(self)

    def send(self, course_id: str, message: str) -> None:
        self.mediator.room(course_id).broadcast(self.user_id, message)

    def receive(self, course_id: str, frm: str, message: str) -> None:
        self.inbox.append(f"[{course_id}] from {frm}: {message}")
