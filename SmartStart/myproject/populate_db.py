import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "myproject.settings")
django.setup()

from accounts.models import Subject
from exams.models import Topic, Theory, Question

# Clear existing exams data for safety
Topic.objects.all().delete()

# Русский язык
rus, _ = Subject.objects.get_or_create(name='Русский язык')
t_rus_1 = Topic.objects.create(subject=rus, title='Орфоэпия (Задание 4)', order=1)
Theory.objects.create(topic=t_rus_1, content='<h2>Ударения</h2><p>В задании 4 проверяется знание орфоэпических норм. Запомните: <b>звонИт</b>, <b>каталОг</b>, <b>жалюзИ</b>, <b>красИвее</b>.</p><p>Всегда проверяйте слова по орфоэпическому словнику ФИПИ.</p>')
Question.objects.create(
    topic=t_rus_1,
    text='В каком слове верно выделена буква, обозначающая ударный гласный звук?',
    option_a='позвОнит',
    option_b='бАловать',
    option_c='красивЕе',
    option_d='тОрты',
    correct_option='d'
)
Question.objects.create(
    topic=t_rus_1,
    text='В каком слове верно выделена буква, обозначающая ударный гласный звук?',
    option_a='кУхонный',
    option_b='дОговор',
    option_c='жалюзИ',
    option_d='кАталог',
    correct_option='a'
)

# Математика
math, _ = Subject.objects.get_or_create(name='Математика')
t_math_1 = Topic.objects.create(subject=math, title='Производная (Задание 7)', order=1)
Theory.objects.create(topic=t_math_1, content='<h2>Геометрический смысл производной</h2><p>Значение производной функции в точке касания равно угловому коэффициенту касательной: <b>f\'(x0) = k = tg(a)</b>.</p><p>Если производная положительна, функция возрастает. Если отрицательна - убывает.</p>')
Question.objects.create(
    topic=t_math_1,
    text='Функция задана графиком. В какой точке производная функции положительна?',
    option_a='Там, где функция убывает',
    option_b='В точке максимума',
    option_c='В точке минимума',
    option_d='Там, где функция возрастает',
    correct_option='d'
)

print("Данные успешно добавлены!")
