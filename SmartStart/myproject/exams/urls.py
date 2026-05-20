from django.urls import path
from . import views

urlpatterns = [
    path('subject/<int:subject_id>/', views.subject_detail, name='subject_detail'),
    path('topic/<int:topic_id>/theory/', views.theory_view, name='theory_view'),
    path('topic/<int:topic_id>/practice/', views.practice_view, name='practice_view'),
    path('subject/<int:subject_id>/mock/', views.mock_exam_view, name='mock_exam_view'),
    path('mock_result/<int:result_id>/', views.mock_exam_result, name='mock_exam_result'),
    path('mistakes/', views.mistakes_view, name='mistakes_view'),
]
