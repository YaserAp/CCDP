from __future__ import annotations
from dataclasses import dataclass
from ..core.command import Command
from ..courses.prototype import CourseTemplate
from ..services.enrollment_service import EnrollmentService

@dataclass
class CreateCourseCommand(Command):
    repo: object
    course_id: str
    template: CourseTemplate
    _created: bool = False

    def execute(self) -> None:
        self.repo.save(self.course_id, {
            "title": self.template.title,
            "description": self.template.description,
            "tags": list(self.template.tags),
            "status": "DRAFT"
        })
        self._created = True
        print(f"[CMD] create course {self.course_id}")

    def undo(self) -> None:
        if self._created:
            print(f"[CMD] undo create (demo) {self.course_id}")

@dataclass
class PublishCourseCommand(Command):
    repo: object
    course_id: str
    _prev: str | None = None

    def execute(self) -> None:
        data = self.repo.get(self.course_id)
        self._prev = data.get("status")
        data["status"] = "PUBLISHED"
        self.repo.save(self.course_id, data)
        print(f"[CMD] publish course {self.course_id}")

    def undo(self) -> None:
        if self._prev is None:
            return
        data = self.repo.get(self.course_id)
        data["status"] = self._prev
        self.repo.save(self.course_id, data)
        print(f"[CMD] undo publish -> {self._prev}")

@dataclass
class EnrollCourseCommand(Command):
    enrollment: EnrollmentService
    user_id: str
    course_id: str
    price: int
    method: str
    _done: bool = False

    def execute(self) -> None:
        ctx = self.enrollment.enroll(self.user_id, self.course_id, self.price, self.method)
        self._done = ctx.enrolled
        print(f"[CMD] enroll {self.user_id} -> {self.course_id} ok={ctx.enrolled}")

    def undo(self) -> None:
        # demo undo: remove enrollment
        if self._done:
            self.enrollment.enrollments.get(self.user_id, set()).discard(self.course_id)
            print(f"[CMD] undo enroll {self.user_id} -> {self.course_id}")
