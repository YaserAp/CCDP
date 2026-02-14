from __future__ import annotations
from dataclasses import dataclass
from typing import Protocol
from .composite import ContentComponent

class EnrollmentChecker(Protocol):
    def is_enrolled(self, user_id: str, course_id: str) -> bool: ...

class ContentService(Protocol):
    def get_content(self) -> ContentComponent: ...

@dataclass
class RealCourseContentService(ContentService):
    root: ContentComponent
    def get_content(self) -> ContentComponent:
        return self.root

@dataclass
class ContentAccessProxy(ContentService):
    user_id: str
    course_id: str
    enrollment: EnrollmentChecker
    real: ContentService

    def get_content(self) -> ContentComponent:
        if not self.enrollment.is_enrolled(self.user_id, self.course_id):
            raise PermissionError("Konten hanya bisa diakses setelah enrollment.")
        return self.real.get_content()
