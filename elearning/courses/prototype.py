from __future__ import annotations
from dataclasses import dataclass, field
from copy import deepcopy
from typing import List

@dataclass
class CourseTemplate:
    title: str
    description: str
    tags: List[str] = field(default_factory=list)

    def clone(self, *, title: str | None = None, extra_tags: list[str] | None = None) -> "CourseTemplate":
        copied: CourseTemplate = deepcopy(self)
        if title is not None:
            copied.title = title
        if extra_tags:
            copied.tags.extend(extra_tags)
        return copied
