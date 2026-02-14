from __future__ import annotations
from dataclasses import dataclass
from ..core.abstract_factory import ComponentFactory
from ..courses.prototype import CourseTemplate

@dataclass
class CourseService:
    factory: ComponentFactory

    def create_course_from_template(self, course_id: str, template: CourseTemplate) -> None:
        repo = self.factory.create_course_repo()
        repo.save(course_id, {
            "title": template.title,
            "description": template.description,
            "tags": list(template.tags),
            "status": "DRAFT"
        })

    def publish_course(self, repo, course_id: str) -> None:
        data = repo.get(course_id)
        data["status"] = "PUBLISHED"
        repo.save(course_id, data)
