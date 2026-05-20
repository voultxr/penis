import json
from django.urls import path
from django.shortcuts import render, redirect
from django.contrib import messages
from django.db import transaction
from django.contrib import admin
from accounts.models import Subject
from .models import Topic, Theory, Question, UserProgress, UserMistake, DailyTip

@admin.register(Topic)
class TopicAdmin(admin.ModelAdmin):
    list_display = ('title', 'subject', 'order', 'exam_type')
    list_filter = ('subject', 'exam_type')
    change_list_template = "admin/exams/topic/change_list.html"

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('import-json/', self.admin_site.admin_view(self.import_json_view), name='exams_topic_import_json'),
        ]
        return custom_urls + urls

    def import_json_view(self, request):
        if request.method == "POST":
            json_file = request.FILES.get("json_file")
            if not json_file:
                messages.error(request, "Файл не выбран!")
                return redirect("..")
            
            try:
                data = json.load(json_file)
                with transaction.atomic():
                    for item in data:
                        subject_name = item.get("subject")
                        exam_type = item.get("exam_type", "EGE")
                        topic_title = item.get("topic")
                        theory_text = item.get("theory")
                        questions = item.get("questions", [])
                        
                        subject, _ = Subject.objects.get_or_create(name=subject_name)
                        topic, _ = Topic.objects.get_or_create(
                            subject=subject, 
                            title=topic_title,
                            defaults={"exam_type": exam_type, "order": 1}
                        )
                        
                        if theory_text:
                            Theory.objects.update_or_create(
                                topic=topic,
                                defaults={"content": theory_text}
                            )
                            
                        for q in questions:
                            opts = q.get("options", {})
                            Question.objects.update_or_create(
                                topic=topic,
                                text=q.get("text"),
                                defaults={
                                    "option_a": opts.get("a", ""),
                                    "option_b": opts.get("b", ""),
                                    "option_c": opts.get("c", ""),
                                    "option_d": opts.get("d", ""),
                                    "correct_option": q.get("correct", "a")
                                }
                            )
                messages.success(request, f"Успешно загружено {len(data)} тем!")
            except Exception as e:
                messages.error(request, f"Ошибка при обработке файла: {e}")
            return redirect("..")
        
        context = dict(
            self.admin_site.each_context(request),
            opts=self.model._meta,
        )
        return render(request, "admin/exams/topic/import_json.html", context)

@admin.register(Theory)
class TheoryAdmin(admin.ModelAdmin):
    list_display = ('topic',)

@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ('text', 'topic', 'correct_option')
    list_filter = ('topic__subject', 'topic')

@admin.register(UserProgress)
class UserProgressAdmin(admin.ModelAdmin):
    list_display = ('user', 'topic', 'theory_read', 'questions_answered', 'correct_answers', 'is_completed')
    list_filter = ('topic__subject', 'is_completed')

@admin.register(UserMistake)
class UserMistakeAdmin(admin.ModelAdmin):
    list_display = ('user', 'question', 'date_added')
    list_filter = ('user',)

@admin.register(DailyTip)
class DailyTipAdmin(admin.ModelAdmin):
    list_display = ('text',)
    change_list_template = "admin/exams/dailytip/change_list.html"

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('import-json/', self.admin_site.admin_view(self.import_json_view), name='exams_dailytip_import_json'),
        ]
        return custom_urls + urls

    def import_json_view(self, request):
        if request.method == "POST":
            json_file = request.FILES.get("json_file")
            if not json_file:
                messages.error(request, "Файл не выбран!")
                return redirect("..")
            
            try:
                data = json.load(json_file)
                with transaction.atomic():
                    for item in data:
                        text = item.get("text")
                        if text:
                            DailyTip.objects.create(text=text)
                messages.success(request, f"Успешно загружено {len(data)} советов!")
            except Exception as e:
                messages.error(request, f"Ошибка при обработке файла: {e}")
            return redirect("..")
        
        context = dict(
            self.admin_site.each_context(request),
            opts=self.model._meta,
        )
        return render(request, "admin/exams/dailytip/import_json.html", context)
