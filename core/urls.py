from django.urls import path
from django.contrib.auth import views as auth_views
from . import views
from . import progress_views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),

    path(
        'login/',
        auth_views.LoginView.as_view(
            template_name='login.html',
            redirect_authenticated_user=True
        ),
        name='login'
    ),

    path(
        'logout/',
        auth_views.LogoutView.as_view(),
        name='logout'
    ),

    path('library/', views.library, name='library'),
    path('upload/', views.upload_material, name='upload_material'),
    path('summaries/', views.summaries, name='summaries'),
    path('flashcards/', views.flashcards, name='flashcards'),
    path('quizzes/', views.quizzes, name='quizzes'),
    path('planner/', views.planner, name='planner'),

    path('progress/', progress_views.progress, name='progress'),
    path(
        'progress/record-session/',
        progress_views.record_study_session,
        name='record_study_session'
    ),
]
