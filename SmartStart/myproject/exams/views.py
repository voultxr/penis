import random
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.contrib import messages
from accounts.models import Subject
from .models import Topic, Theory, Question, UserProgress, MockExamResult, UserMistake

@login_required
def subject_detail(request, subject_id):
    subject = get_object_or_404(Subject, id=subject_id)
    profile = request.user.userprofile
    topics = subject.topics.filter(exam_type=profile.exam_type)
    
    topic_data = []
    for topic in topics:
        try:
            theory = getattr(topic, 'theory', None)
        except:
            theory = None
            
        progress, created = UserProgress.objects.get_or_create(user=request.user, topic=topic)
        total_questions = topic.questions.count()
        topic_data.append({
            'topic': topic,
            'theory': theory,
            'has_practice': total_questions > 0,
            'progress': progress,
            'total_questions': total_questions,
        })
    
    context = {
        'subject': subject,
        'topic_data': topic_data,
    }
    return render(request, 'exams/subject_detail.html', context)

@login_required
def theory_view(request, topic_id):
    topic = get_object_or_404(Topic, id=topic_id)
    theory = getattr(topic, 'theory', None)
    
    progress, created = UserProgress.objects.get_or_create(user=request.user, topic=topic)
    if not progress.theory_read:
        progress.theory_read = True
        progress.save()
        
    context = {
        'topic': topic,
        'theory': theory,
    }
    return render(request, 'exams/theory.html', context)

@login_required
def practice_view(request, topic_id):
    topic = get_object_or_404(Topic, id=topic_id)
    questions = topic.questions.all()
    progress, created = UserProgress.objects.get_or_create(user=request.user, topic=topic)
    
    if request.method == 'POST':
        score = 0
        total = questions.count()
        for q in questions:
            user_answer = request.POST.get(f'question_{q.id}')
            if user_answer:
                if user_answer == q.correct_option:
                    score += 1
                    UserMistake.objects.filter(user=request.user, question=q).delete()
                else:
                    UserMistake.objects.get_or_create(user=request.user, question=q)
                
        if score > progress.correct_answers:
            progress.correct_answers = score
        progress.questions_answered = total
        if total > 0 and score == total:
            progress.is_completed = True
        progress.save()
        
        context = {
            'topic': topic,
            'score': score,
            'total': total,
        }
        return render(request, 'exams/practice_result.html', context)

    context = {
        'topic': topic,
        'questions': questions,
        'progress': progress,
    }
    return render(request, 'exams/practice.html', context)

@login_required
def mock_exam_view(request, subject_id):
    subject = get_object_or_404(Subject, id=subject_id)
    profile = request.user.userprofile
    topics = subject.topics.filter(exam_type=profile.exam_type)
    all_questions = list(Question.objects.filter(topic__in=topics))
    
    num_questions = min(len(all_questions), 5) # Например, 5 заданий для пробника
    
    if request.method == 'POST':
        question_ids = request.POST.getlist('question_ids')
        score = 0
        for qid in question_ids:
            q = get_object_or_404(Question, id=qid)
            user_ans = request.POST.get(f'question_{qid}')
            if user_ans:
                if user_ans == q.correct_option:
                    score += 1
                    UserMistake.objects.filter(user=request.user, question=q).delete()
                else:
                    UserMistake.objects.get_or_create(user=request.user, question=q)
                
        result = MockExamResult.objects.create(
            user=request.user,
            subject=subject,
            score=score,
            total_questions=len(question_ids)
        )
        return redirect('mock_exam_result', result_id=result.id)

    selected_questions = random.sample(all_questions, num_questions) if num_questions > 0 else []
    
    context = {
        'subject': subject,
        'questions': selected_questions,
    }
    return render(request, 'exams/mock_exam.html', context)

@login_required
def mock_exam_result(request, result_id):
    result = get_object_or_404(MockExamResult, id=result_id, user=request.user)
    context = {'result': result}
    return render(request, 'exams/mock_exam_result.html', context)

@login_required
def mistakes_view(request):
    mistakes = UserMistake.objects.filter(user=request.user)
    
    if request.method == 'POST':
        score = 0
        total = 0
        question_ids = request.POST.getlist('question_ids')
        for qid in question_ids:
            q = get_object_or_404(Question, id=qid)
            user_ans = request.POST.get(f'question_{qid}')
            if user_ans:
                total += 1
                if user_ans == q.correct_option:
                    score += 1
                    UserMistake.objects.filter(user=request.user, question=q).delete()
        
        messages.success(request, f'Вы исправили {score} ошибок!')
        return redirect('dashboard')
    
    questions = [m.question for m in mistakes]
    random.shuffle(questions)
    
    context = {
        'questions': questions[:10], # Максимум 10 ошибок за раз
        'total_mistakes': len(questions)
    }
    return render(request, 'exams/mistakes.html', context)
