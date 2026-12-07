from app import create_app, db
from app.models import Task
import json

app = create_app()
app.app_context().push()

tasks_data = [
    # 1
    {'title': 'Привет, мир!', 'desc': 'Напишите программу, которая выводит на экран фразу: Hello, World!', 'code': '# Напишите ваш код ниже\n', 'tests': [{'input': '', 'expected_output': 'Hello, World!'}]},
    # 2
    {'title': 'Сумма двух чисел', 'desc': 'Считайте два целых числа из ввода (каждое с новой строки) и выведите их сумму.', 'code': 'a = int(input())\nb = int(input())\n# Выведите сумму\n', 'tests': [{'input': '2\n3\n', 'expected_output': '5'}, {'input': '-5\n10\n', 'expected_output': '5'}]},
    # 3
    {'title': 'Четное или нечетное', 'desc': 'Считайте число и выведите "Четное", если оно делится на 2 без остатка, иначе выведите "Нечетное".', 'code': 'n = int(input())\n# Напишите условие\n', 'tests': [{'input': '4\n', 'expected_output': 'Четное'}, {'input': '7\n', 'expected_output': 'Нечетное'}, {'input': '0\n', 'expected_output': 'Четное'}]},
    # 4
    {'title': 'Максимум из трех', 'desc': 'Считайте три числа и выведите наибольшее из них.', 'code': 'a = int(input())\nb = int(input())\nc = int(input())\n# Найдите максимум\n', 'tests': [{'input': '1\n2\n3\n', 'expected_output': '3'}, {'input': '10\n5\n8\n', 'expected_output': '10'}]},
    # 5
    {'title': 'Факториал', 'desc': 'Считайте число N и выведите его факториал (N!).', 'code': 'n = int(input())\n# Вычислите факториал\n', 'tests': [{'input': '5\n', 'expected_output': '120'}, {'input': '1\n', 'expected_output': '1'}]},
    # 6
    {'title': 'Длина строки', 'desc': 'Считайте строку и выведите количество символов в ней.', 'code': 's = input()\n# Выведите длину строки\n', 'tests': [{'input': 'Привет\n', 'expected_output': '6'}, {'input': '\n', 'expected_output': '0'}]},
    # 7
    {'title': 'Перевод в верхний регистр', 'desc': 'Считайте строку и выведите её в верхнем регистре.', 'code': 's = input()\n# Выведите строку в верхнем регистре\n', 'tests': [{'input': 'python\n', 'expected_output': 'PYTHON'}, {'input': 'Hello World\n', 'expected_output': 'HELLO WORLD'}]},
    # 8
    {'title': 'Сумма чисел от 1 до N', 'desc': 'Считайте число N и выведите сумму всех чисел от 1 до N.', 'code': 'n = int(input())\n# Выведите сумму\n', 'tests': [{'input': '5\n', 'expected_output': '15'}, {'input': '10\n', 'expected_output': '55'}]},
    # 9
    {'title': 'Список квадратов', 'desc': 'Считайте число N и выведите список квадратов чисел от 1 до N через пробел.', 'code': 'n = int(input())\n# Выведите квадраты чисел\n', 'tests': [{'input': '3\n', 'expected_output': '1 4 9'}, {'input': '5\n', 'expected_output': '1 4 9 16 25'}]},
    # 10
    {'title': 'Проверка палиндрома', 'desc': 'Считайте строку и выведите "Да", если она читается одинаково в обоих направлениях, иначе "Нет".', 'code': 's = input()\n# Проверьте палиндром\n', 'tests': [{'input': 'шалаш\n', 'expected_output': 'Да'}, {'input': 'привет\n', 'expected_output': 'Нет'}]},
    # 11
    {'title': 'Количество гласных', 'desc': 'Считайте строку и выведите количество гласных букв (a, e, i, o, u, а, е, ё, и, о, у, ы, э, ю, я).', 'code': 's = input().lower()\nvowels = "aeiouаеёиоуыэюя"\n# Посчитайте гласные\n', 'tests': [{'input': 'Привет\n', 'expected_output': '2'}, {'input': 'Hello\n', 'expected_output': '2'}]},
    # 12
    {'title': 'Обратный порядок', 'desc': 'Считайте три числа и выведите их в обратном порядке через пробел.', 'code': 'a, b, c = map(int, input().split())\n# Выведите в обратном порядке\n', 'tests': [{'input': '1 2 3\n', 'expected_output': '3 2 1'}, {'input': '10 20 30\n', 'expected_output': '30 20 10'}]},
    # 13
    {'title': 'Среднее арифметическое', 'desc': 'Считайте список чисел через пробел и выведите их среднее арифметическое.', 'code': 'nums = list(map(float, input().split()))\n# Найдите среднее\n', 'tests': [{'input': '1 2 3 4\n', 'expected_output': '2.5'}, {'input': '10 20\n', 'expected_output': '15.0'}]},
    # 14
    {'title': 'Удаление пробелов', 'desc': 'Считайте строку и выведите её без пробелов.', 'code': 's = input()\n# Удалите пробелы\n', 'tests': [{'input': 'Привет мир\n', 'expected_output': 'Приветмир'}, {'input': 'a b c\n', 'expected_output': 'abc'}]},
    # 15
    {'title': 'Таблица умножения', 'desc': 'Считайте число N и выведите таблицу умножения для него от 1 до 5 (каждое на новой строке, формат: N * i = результат).', 'code': 'n = int(input())\n# Выведите таблицу\n', 'tests': [{'input': '3\n', 'expected_output': '3 * 1 = 3\n3 * 2 = 6\n3 * 3 = 9\n3 * 4 = 12\n3 * 5 = 15'}]},
    # 16
    {'title': 'Числа Фибоначчи', 'desc': 'Считайте число N и выведите N-ное число Фибоначчи. Последовательность: 0, 1, 1, 2, 3, 5...', 'code': 'n = int(input())\n# Найдите число Фибоначчи\n', 'tests': [{'input': '0\n', 'expected_output': '0'}, {'input': '5\n', 'expected_output': '5'}, {'input': '10\n', 'expected_output': '55'}]},
    # 17
    {'title': 'Минимальный элемент', 'desc': 'Считайте числа через пробел и выведите минимальное.', 'code': 'nums = list(map(int, input().split()))\n# Найдите минимум\n', 'tests': [{'input': '5 2 8 1 9\n', 'expected_output': '1'}, {'input': '-3 -1 -5\n', 'expected_output': '-5'}]},
    # 18
    {'title': 'Абсолютное значение', 'desc': 'Считайте число и выведите его абсолютное значение (модуль).', 'code': 'n = int(input())\n# Выведите модуль\n', 'tests': [{'input': '-5\n', 'expected_output': '5'}, {'input': '10\n', 'expected_output': '10'}, {'input': '0\n', 'expected_output': '0'}]},
    # 19
    {'title': 'Количество слов', 'desc': 'Считайте строку и выведите количество слов в ней.', 'code': 's = input()\n# Посчитайте слова\n', 'tests': [{'input': 'Привет мир\n', 'expected_output': '2'}, {'input': 'Python is awesome\n', 'expected_output': '3'}, {'input': 'Одно\n', 'expected_output': '1'}]},
    # 20
    {'title': 'Сумма цифр', 'desc': 'Считайте целое число и выведите сумму его цифр.', 'code': 'n = input()\n# Найдите сумму цифр\n', 'tests': [{'input': '123\n', 'expected_output': '6'}, {'input': '999\n', 'expected_output': '27'}, {'input': '0\n', 'expected_output': '0'}]}
]

for item in tasks_data:
    if not Task.query.filter_by(title=item['title']).first():
        t = Task(
            title=item['title'],
            description=item['desc'],
            initial_code=item['code'],
            test_cases=json.dumps(item['tests'], ensure_ascii=False)
        )
        db.session.add(t)

db.session.commit()
print(f'Успешно добавлено {len(tasks_data)} задач!')