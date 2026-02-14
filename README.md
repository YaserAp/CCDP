# CCDP — E‑Learning Domain (9 Design Patterns, lebih “kerasa” domain)

Project ini menunjukkan 9 design pattern (3 creational, 3 structural, 3 behavioral) dalam 1 domain sistem E‑Learning
yang utuh: **Course Authoring → Enrollment + Payment → Kontrol Akses Konten → Notifikasi → Forum Diskusi Course**.

## 9 Design Patterns
### Creational
1) Abstract Factory — memilih keluarga komponen (repo, payment gateway, notifier) untuk Production/Testing  
2) Prototype — clone template course untuk authoring cepat  
3) Object Pool — pool HTTP client / koneksi gateway untuk pembayaran (lebih domain daripada “DB dummy”)

### Structural
4) Composite — struktur konten course (CourseOutline: Section/Lesson)  
5) Proxy — kontrol akses konten (enrolled-only)  
6) Bridge — notifikasi (abstraction) dipisah dari channel (email/sms/push)

### Behavioral
7) Command — aksi bisnis sebagai objek (CreateCourse, PublishCourse, EnrollCourse) + history/undo sederhana  
8) Chain of Responsibility — pipeline enrollment: validate → charge → enroll → notify  
9) Mediator — forum diskusi per-course: user berkomunikasi via mediator (DiscussionRoom)

## Run demo
```bash
python -m elearning.main
```

## Run tests
```bash
pytest -q
```
