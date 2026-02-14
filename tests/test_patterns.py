from elearning.core.abstract_factory import SandboxFactory
from elearning.core.object_pool import ObjectPool, FakeHttpClient
from elearning.payments.gateway import DummyGateway
from elearning.courses.prototype import CourseTemplate
from elearning.courses.composite import Section, Lesson
from elearning.services.enrollment_service import EnrollmentService
from elearning.courses.proxy import RealCourseContentService, ContentAccessProxy
from elearning.forum.mediator import ForumMediator, ForumUser
from elearning.core.command import CommandInvoker
from elearning.app.commands import EnrollCourseCommand

def test_object_pool_reuse_for_gateway_client():
    counter = {"n": 0}
    def make():
        counter["n"] += 1
        return FakeHttpClient(id=counter["n"])
    pool = ObjectPool(make, max_size=1)
    gw = DummyGateway(pool=pool)

    tx1 = gw.charge("u1", 100, "cc")
    tx2 = gw.charge("u1", 100, "cc")
    assert tx1.split("_")[1] == tx2.split("_")[1]  # same client.id reused

def test_prototype_clone():
    t = CourseTemplate("A", "d", ["x"])
    c = t.clone(title="B", extra_tags=["y"])
    assert t.title == "A"
    assert c.title == "B"
    assert c.tags == ["x", "y"]

def test_composite_duration():
    root = Section("root")
    s = Section("sec")
    s.add(Lesson("l1", 10))
    s.add(Lesson("l2", 5))
    root.add(s)
    assert root.duration_minutes() == 15

def test_chain_enroll_and_proxy_access():
    factory = SandboxFactory()
    enrollment = EnrollmentService(factory=factory)
    root = Section("root")
    root.add(Lesson("l1", 10))
    proxy = ContentAccessProxy(
        user_id="u1",
        course_id="c1",
        enrollment=enrollment,
        real=RealCourseContentService(root)
    )

    # before enroll -> blocked
    try:
        proxy.get_content()
        assert False
    except PermissionError:
        pass

    ctx = enrollment.enroll("u1", "c1", price=100, payment_method="cc")
    assert ctx.enrolled is True
    assert ctx.transaction_id is not None

    # after enroll -> allowed
    assert proxy.get_content().duration_minutes() == 10

def test_mediator_per_course_room():
    med = ForumMediator()
    a = ForumUser("a", med)
    b = ForumUser("b", med)
    a.join_course_room("c1")
    b.join_course_room("c1")
    a.send("c1", "hi")
    assert b.inbox == ["[c1] from a: hi"]

def test_command_enroll_and_undo_blocks_proxy():
    factory = SandboxFactory()
    enrollment = EnrollmentService(factory=factory)
    root = Section("root")
    root.add(Lesson("l1", 10))
    proxy = ContentAccessProxy(
        user_id="u1",
        course_id="c1",
        enrollment=enrollment,
        real=RealCourseContentService(root)
    )

    inv = CommandInvoker()
    inv.run(EnrollCourseCommand(enrollment, "u1", "c1", 100, "cc"))
    assert proxy.get_content().duration_minutes() == 10

    inv.rollback_last()  # undo enroll
    try:
        proxy.get_content()
        assert False
    except PermissionError:
        pass
