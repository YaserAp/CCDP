from __future__ import annotations
from elearning.core.abstract_factory import ProductionFactory
from elearning.courses.prototype import CourseTemplate
from elearning.courses.composite import Section, Lesson
from elearning.courses.proxy import RealCourseContentService, ContentAccessProxy
from elearning.notifications.bridge import CourseNotifier, PushChannel
from elearning.core.command import CommandInvoker
from elearning.services.enrollment_service import EnrollmentService
from elearning.forum.mediator import ForumMediator, ForumUser
from elearning.app.commands import CreateCourseCommand, PublishCourseCommand, EnrollCourseCommand

def demo():
    factory = ProductionFactory()

    # Abstract Factory -> repo, gateway, notifier
    repo = factory.create_course_repo()

    # Prototype -> template clone
    template = CourseTemplate("Python Dasar", "Belajar dari nol", ["python", "beginner"])
    adv = template.clone(title="Python Lanjutan", extra_tags=["oop"])

    # Command -> create + publish course
    invoker = CommandInvoker()
    invoker.run(CreateCourseCommand(repo, "COURSE-ADV", adv))
    invoker.run(PublishCourseCommand(repo, "COURSE-ADV"))

    # Composite -> build course content tree
    root = Section("Python Lanjutan")
    oop = Section("OOP")
    oop.add(Lesson("Class & Object", 25))
    oop.add(Lesson("Inheritance", 20))
    root.add(oop)

    # Enrollment (Chain) + Proxy -> access control
    enrollment = EnrollmentService(factory=factory)
    proxy = ContentAccessProxy(
        user_id="student_1",
        course_id="COURSE-ADV",
        enrollment=enrollment,
        real=RealCourseContentService(root)
    )

    try:
        proxy.get_content()
    except PermissionError as e:
        print("[PROXY] blocked:", e)

    # Command -> enroll (internally runs Chain: validate->pay->enroll->notify)
    invoker.run(EnrollCourseCommand(enrollment, "student_1", "COURSE-ADV", 100_000, "transfer"))

    # Now proxy allows
    content = proxy.get_content()
    print("[COMPOSITE] duration:", content.duration_minutes(), "minutes")
    print(content.outline())

    # Bridge -> notifier abstraction stays same, channel can change
    notifier = CourseNotifier(channel=PushChannel(), course_id="COURSE-ADV")
    notifier.notify("student_1", "Update Materi", "Modul Inheritance ditambah contoh")

    # Mediator -> forum diskusi per course
    med = ForumMediator()
    s = ForumUser("student_1", med)
    l = ForumUser("lecturer_1", med)
    s.join_course_room("COURSE-ADV")
    l.join_course_room("COURSE-ADV")
    s.send("COURSE-ADV", "Pak, bedanya composition vs inheritance apa?")
    print("[MEDIATOR] lecturer inbox:", l.inbox)

    # Command rollback demo
    invoker.rollback_last()  # undo enroll
    try:
        proxy.get_content()
        print("[PROXY] still accessible (should not)")
    except PermissionError:
        print("[CMD+PROXY] after undo enroll, access blocked again")

if __name__ == "__main__":
    demo()
