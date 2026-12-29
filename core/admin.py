from django.contrib import admin
from .models import (
    StudyMaterial,
    StudySummary,
    Flashcard,
    QuizQuestion,
    QuizAttempt,
    StudyTask,
    StudySession,
)

admin.site.register(StudyMaterial)
admin.site.register(StudySummary)
admin.site.register(Flashcard)
admin.site.register(QuizQuestion)
admin.site.register(QuizAttempt)
admin.site.register(StudyTask)
admin.site.register(StudySession)
