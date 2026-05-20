from django.db import models
from django.contrib.auth.models import User
from accounts.models import Subject

class Topic(models.Model):
    EXAM_CHOICES = [
        ('OGE', 'ОГЭ'),
        ('EGE', 'ЕГЭ'),
    ]
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='topics')
    title = models.CharField(max_length=200)
    order = models.PositiveIntegerField(default=0)
    exam_type = models.CharField(max_length=3, choices=EXAM_CHOICES, default='EGE')

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return f"{self.subject.name} - {self.title}"

class Theory(models.Model):
    topic = models.OneToOneField(Topic, on_delete=models.CASCADE, related_name='theory')
    content = models.TextField(help_text="Содержание теории (можно использовать HTML или Markdown)")

    def __str__(self):
        return f"Теория: {self.topic.title}"

class Question(models.Model):
    topic = models.ForeignKey(Topic, on_delete=models.CASCADE, related_name='questions')
    text = models.TextField()
    option_a = models.CharField(max_length=255)
    option_b = models.CharField(max_length=255)
    option_c = models.CharField(max_length=255)
    option_d = models.CharField(max_length=255)
    
    CORRECT_CHOICES = [
        ('a', 'Option A'),
        ('b', 'Option B'),
        ('c', 'Option C'),
        ('d', 'Option D'),
    ]
    correct_option = models.CharField(max_length=1, choices=CORRECT_CHOICES)
    explanation = models.TextField(blank=True, help_text="Объяснение правильного ответа (необязательно)")

    def __str__(self):
        return f"Вопрос по {self.topic.title}: {self.text[:50]}"

class UserProgress(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='progress')
    topic = models.ForeignKey(Topic, on_delete=models.CASCADE)
    theory_read = models.BooleanField(default=False)
    questions_answered = models.PositiveIntegerField(default=0)
    correct_answers = models.PositiveIntegerField(default=0)
    is_completed = models.BooleanField(default=False)

    class Meta:
        unique_together = ('user', 'topic')

    def __str__(self):
        return f"{self.user.username} - {self.topic.title}"

class MockExamResult(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='mock_exams')
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    score = models.PositiveIntegerField(default=0)
    total_questions = models.PositiveIntegerField(default=0)
    date_taken = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.subject.name} ({self.score}/{self.total_questions})"

class UserMistake(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='mistakes')
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    date_added = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'question')

    def __str__(self):
        return f"{self.user.username} - Mistake in Question {self.question.id}"

class DailyTip(models.Model):
    text = models.CharField(max_length=500)

    def __str__(self):
        return self.text[:50]
