from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_http_methods

from .forms import ExamForm
from .models import Answer, Choice, Exam, Question, Submission
from proctoring.models import ProctoringSession


def staff_required(user):
    return user.is_staff or user.is_superuser


@login_required
def exam_list(request):
    exams = Exam.objects.all().order_by("start_time")
    return render(request, "exams/exam_list.html", {"exams": exams})


@login_required
def exam_detail(request, pk):
    exam = get_object_or_404(Exam, pk=pk)
    now = timezone.now()
    if now < exam.start_time:
        messages.info(request, "This exam has not started yet.")
        return redirect("exam_list")
    if now > exam.end_time:
        messages.error(request, "This exam has ended.")
        return redirect("exam_list")

    if request.method == "POST":
        if timezone.now() > exam.end_time:
            messages.error(request, "Time is over. Submission not accepted.")
            return redirect("exam_list")
        submission, _ = Submission.objects.get_or_create(exam=exam, student=request.user)
        submission.answers.all().delete()
        score = 0
        for question in exam.questions.all():
            choice_id = request.POST.get(f"question_{question.id}")
            choice = Choice.objects.filter(id=choice_id).first()
            Answer.objects.create(submission=submission, question=question, selected_choice=choice)
            if choice and choice.is_correct:
                score += 1
        total = exam.questions.count() or 1
        submission.score = (score / total) * 100
        submission.submitted_at = timezone.now()
        submission.save()
        return redirect("exam_result", pk=submission.pk)

    # Start or fetch proctoring session for this exam
    session, _ = ProctoringSession.objects.get_or_create(exam=exam, student=request.user)
    return render(
        request,
        "exams/exam_detail.html",
        {
            "exam": exam,
            "session": session,
            "PROCTORING_FRAME_INTERVAL": getattr(settings, "PROCTORING_FRAME_INTERVAL", 1.0),
            "now_iso": timezone.now().isoformat(),
        },
    )


@login_required
def exam_result(request, pk):
    submission = get_object_or_404(Submission, pk=pk, student=request.user)
    return render(request, "exams/exam_result.html", {"submission": submission})


# ---------- Management ----------

@login_required
@user_passes_test(staff_required)
def manage_list(request):
    exams = Exam.objects.all().order_by("-start_time")
    return render(request, "exams/manage_list.html", {"exams": exams})


@login_required
@user_passes_test(staff_required)
def manage_create(request):
    if request.method == "POST":
        form = ExamForm(request.POST, request.FILES)
        if form.is_valid():
            exam = form.save()
            messages.success(request, "Exam created.")
            return redirect("manage_exams")
    else:
        form = ExamForm()
    return render(request, "exams/manage_form.html", {"form": form, "title": "Create exam"})


@login_required
@user_passes_test(staff_required)
def manage_edit(request, pk):
    exam = get_object_or_404(Exam, pk=pk)
    if request.method == "POST":
        form = ExamForm(request.POST, request.FILES, instance=exam)
        if form.is_valid():
            form.save()
            messages.success(request, "Exam updated.")
            return redirect("manage_exams")
    else:
        form = ExamForm(instance=exam)
    return render(request, "exams/manage_form.html", {"form": form, "title": "Edit exam", "exam": exam})
