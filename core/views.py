from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages
from django.utils import timezone
from django.db.models import Count

from .models import (
    StudyMaterial, StudySummary, Flashcard,
    QuizQuestion, QuizAttempt, StudyTask, StudySession
)

import random
import re

from .summarization import summarize_text
from .document_reader import extract_document_text


def home(request):
    if not request.user.is_authenticated:
        return redirect('register')

    user = request.user

    context = {
        'materials_count': StudyMaterial.objects.filter(user=user).count(),
        'flashcards_count': Flashcard.objects.filter(user=user).count(),
        'quizzes_count': QuizAttempt.objects.filter(user=user).count(),
        'sessions_count': StudySession.objects.filter(user=user).count(),
        'recent_materials': StudyMaterial.objects.filter(user=user).order_by('-uploaded_at')[:5],
        'tasks': StudyTask.objects.filter(user=user, completed=False)[:5],
    }

    return render(request, 'home.html', context)


def register(request):
    if request.user.is_authenticated:
        return redirect('home')

    form = UserCreationForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        return redirect('home')

    return render(request, 'register.html', {'form': form})


@login_required
def library(request):
    materials = StudyMaterial.objects.filter(user=request.user).order_by('-uploaded_at')
    return render(request, 'library.html', {'materials': materials})


@login_required
def upload_material(request):
    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        content = request.POST.get('content', '').strip()
        uploaded_file = request.FILES.get('file')

        if not title:
            messages.error(request, 'Please enter a title.')
            return render(request, 'upload.html')

        if not content and not uploaded_file:
            messages.error(request, 'Enter notes or upload a document.')
            return render(request, 'upload.html')

        if uploaded_file:
            allowed_extensions = ('.pdf', '.docx', '.txt')

            if not uploaded_file.name.lower().endswith(allowed_extensions):
                messages.error(
                    request,
                    'Please upload a PDF, DOCX, or TXT file.'
                )
                return render(request, 'upload.html')

            try:
                content = extract_document_text(uploaded_file)
                uploaded_file.seek(0)

            except Exception:
                messages.error(
                    request,
                    'We could not read this document. Please check the file and try again.'
                )
                return render(request, 'upload.html')

        StudyMaterial.objects.create(
            user=request.user,
            title=title,
            file=uploaded_file,
            content=content,
        )

        messages.success(
            request,
            'Your study material was uploaded and its text was extracted successfully!'
        )
        return redirect('library')

    return render(request, 'upload.html')


def split_sentences(text):
    return [
        sentence.strip()
        for sentence in re.split(r'(?<=[.!?])\s+', text)
        if len(sentence.strip().split()) >= 5
    ]


def create_summary(text):
    return summarize_text(text)


@login_required
def summaries(request):
    materials = StudyMaterial.objects.filter(user=request.user)
    summaries_list = StudySummary.objects.filter(user=request.user).order_by('-created_at')

    if request.method == 'POST':
        material_id = request.POST.get('material')

        material = get_object_or_404(
            StudyMaterial,
            id=material_id,
            user=request.user
        )

        if not material.content.strip():
            messages.error(request, 'This material has no text to summarize.')
        else:
            summary = create_summary(material.content)

            StudySummary.objects.create(
                user=request.user,
                material=material,
                title=material.title + ' - Summary',
                content=summary,
            )

            messages.success(request, 'Your summary has been generated!')
            return redirect('summaries')

    return render(request, 'summaries.html', {
        'materials': materials,
        'summaries': summaries_list,
    })


@login_required
def flashcards(request):
    materials = StudyMaterial.objects.filter(user=request.user)

    cards = Flashcard.objects.filter(
        user=request.user
    ).order_by('-created_at')

    if request.method == 'POST':
        material_id = request.POST.get('material')

        material = get_object_or_404(
            StudyMaterial,
            id=material_id,
            user=request.user
        )

        sentences = split_sentences(material.content)

        if not sentences:
            messages.error(
                request,
                'This material does not contain enough text.'
            )
        else:
            Flashcard.objects.filter(
                user=request.user,
                material=material
            ).delete()

            created_count = 0
            used_answers = set()

            for sentence in sentences:
                words = re.findall(
                    r'\b[A-Za-z]{5,}\b',
                    sentence
                )

                if not words:
                    continue

                candidates = [
                    word for word in words
                    if word.lower() not in {
                        'there', 'their', 'which', 'where',
                        'these', 'those', 'about', 'would',
                        'could', 'should', 'other', 'being',
                        'because', 'between', 'through'
                    }
                ]

                if not candidates:
                    continue

                answer = max(candidates, key=len)

                if answer.lower() in used_answers:
                    continue

                question_text = re.sub(
                    re.escape(answer),
                    '________',
                    sentence,
                    count=1,
                    flags=re.IGNORECASE
                )

                Flashcard.objects.create(
                    user=request.user,
                    material=material,
                    question=(
                        'Complete the statement:\n\n'
                        + question_text
                    ),
                    answer=answer,
                )

                used_answers.add(answer.lower())
                created_count += 1

                if created_count >= 15:
                    break

            if created_count:
                messages.success(
                    request,
                    f'{created_count} flashcards generated successfully!'
                )
                return redirect('flashcards')

            messages.error(
                request,
                'Could not create flashcards from this material.'
            )

    return render(request, 'flashcards.html', {
        'materials': materials,
        'cards': cards,
    })


@login_required
def quizzes(request):
    materials = StudyMaterial.objects.filter(user=request.user)

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'generate':
            material_id = request.POST.get('material')

            material = get_object_or_404(
                StudyMaterial, id=material_id, user=request.user
            )

            sentences = split_sentences(material.content)

            QuizQuestion.objects.filter(
                user=request.user, material=material
            ).delete()

            used = set()
            created = 0

            for sentence in sentences:
                words = re.findall(r'\b[A-Za-z]{5,}\b', sentence)

                excluded = {
                    'there', 'their', 'which', 'where', 'these',
                    'those', 'about', 'would', 'could', 'should',
                    'other', 'being', 'because', 'between', 'through'
                }

                candidates = [
                    word for word in words if word.lower() not in excluded
                ]

                if not candidates:
                    continue

                answer = max(candidates, key=len)

                if answer.lower() in used:
                    continue

                distractors = []
                for other in sentences:
                    if other == sentence:
                        continue
                    for word in re.findall(r'\b[A-Za-z]{5,}\b', other):
                        if word.lower() != answer.lower() and word not in distractors:
                            distractors.append(word)

                random.shuffle(distractors)
                options = [answer] + distractors[:3]

                if len(options) < 4:
                    continue

                question_text = re.sub(
                    re.escape(answer),
                    '________',
                    sentence,
                    count=1,
                    flags=re.IGNORECASE
                )

                random.shuffle(options)

                QuizQuestion.objects.create(
                    user=request.user,
                    material=material,
                    question='Complete the statement:\n\n' + question_text,
                    options=options,
                    correct_answer=answer,
                    explanation='The correct answer comes from your uploaded study material.'
                )

                used.add(answer.lower())
                created += 1

                if created >= 10:
                    break

            if created:
                messages.success(request, f'{created} questions generated!')
            else:
                messages.error(request, 'Not enough suitable text to generate a quiz.')

            return redirect('quizzes')

        elif action == 'submit':
            question_ids = request.POST.getlist('question_ids')
            score = 0
            total = 0

            for question_id in question_ids:
                question = get_object_or_404(
                    QuizQuestion, id=question_id, user=request.user
                )
                answer = request.POST.get('answer_' + str(question_id), '')

                if answer == question.correct_answer:
                    score += 1

                total += 1

            if total:
                QuizAttempt.objects.create(
                    user=request.user,
                    score=score,
                    total_questions=total
                )

                messages.success(
                    request, f'Quiz completed! Your score: {score}/{total}'
                )

            QuizQuestion.objects.filter(
                user=request.user, id__in=question_ids
            ).delete()

            return redirect('quizzes')

    questions = QuizQuestion.objects.filter(user=request.user)

    return render(request, 'quizzes.html', {
        'materials': materials,
        'questions': questions,
    })


def planner(request):
    tasks = StudyTask.objects.filter(user=request.user).order_by('completed', 'due_date')

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'add':
            title = request.POST.get('title', '').strip()
            description = request.POST.get('description', '')
            due_date = request.POST.get('due_date') or None

            if title:
                StudyTask.objects.create(
                    user=request.user,
                    title=title,
                    description=description,
                    due_date=due_date,
                )
                messages.success(request, 'Study task added!')
            else:
                messages.error(request, 'Enter a task title.')

        elif action == 'complete':
            task = get_object_or_404(
                StudyTask,
                id=request.POST.get('task_id'),
                user=request.user
            )
            task.completed = not task.completed
            task.save()

        elif action == 'delete':
            task = get_object_or_404(
                StudyTask,
                id=request.POST.get('task_id'),
                user=request.user
            )
            task.delete()

        return redirect('planner')

    return render(request, 'planner.html', {'tasks': tasks})


@login_required
def progress(request):
    attempts = QuizAttempt.objects.filter(user=request.user).order_by('-completed_at')
    sessions = StudySession.objects.filter(user=request.user).order_by('-completed_at')

    total_minutes = sum(session.duration_minutes for session in sessions)
    total_quizzes = attempts.count()
    total_score = sum(a.score for a in attempts)
    total_questions = sum(a.total_questions for a in attempts)

    percentage = round(total_score / total_questions * 100) if total_questions else 0

    return render(request, 'progress.html', {
        'attempts': attempts,
        'sessions': sessions,
        'total_minutes': total_minutes,
        'total_quizzes': total_quizzes,
        'percentage': percentage,
    })



