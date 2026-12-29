from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.db.models import Sum

from .models import QuizAttempt, StudySession


@login_required
def progress(request):
    attempts = QuizAttempt.objects.filter(
        user=request.user
    ).order_by('-completed_at')

    sessions = StudySession.objects.filter(
        user=request.user
    ).order_by('-completed_at')

    totals = attempts.aggregate(
        total_score=Sum('score'),
        total_questions=Sum('total_questions')
    )

    total_quizzes = attempts.count()
    total_score = totals['total_score'] or 0
    total_questions = totals['total_questions'] or 0

    accuracy = (
        round(total_score / total_questions * 100)
        if total_questions else 0
    )

    total_minutes = sessions.aggregate(
        total=Sum('duration_minutes')
    )['total'] or 0

    context = {
        'attempts': attempts,
        'sessions': sessions,
        'total_quizzes': total_quizzes,
        'total_score': total_score,
        'total_questions': total_questions,
        'percentage': accuracy,
        'total_minutes': total_minutes,
        'session_count': sessions.count(),
    }

    return render(request, 'progress.html', context)


@login_required
@require_POST
def record_study_session(request):
    subject = request.POST.get('subject', '').strip()
    duration = request.POST.get('duration_minutes', '').strip()

    try:
        duration = int(duration)
    except (ValueError, TypeError):
        messages.error(request, 'Invalid study session duration.')
        return redirect('progress')

    if duration < 1 or duration > 1440:
        messages.error(request, 'Study duration must be between 1 and 1440 minutes.')
        return redirect('progress')

    StudySession.objects.create(
        user=request.user,
        subject=subject[:200],
        duration_minutes=duration,
    )

    messages.success(request, 'Your study session has been recorded!')
    return redirect('progress')
