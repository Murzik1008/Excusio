from typing import Dict, List

# Заглушки студентов: разные группы, разные ID
MOCK_STUDENTS: Dict[int, dict] = {
    5: {"fullName": "Иванов Иван Иванович", "groupName": "СА-11"},
    6: {"fullName": "Петрова Анна Сергеевна", "groupName": "СА-12"},
    7: {"fullName": "Сидоров Павел Олегович", "groupName": "ИВТ-21"},
}

# Заглушки расписания: разные дисциплины, разные даты
MOCK_SCHEDULE: Dict[int, dict] = {
    3: {"disciplineName": "Системное программирование", "date": "2026-12-16T00:00:00"},
    4: {"disciplineName": "Базы данных", "date": "2026-12-16T00:00:00"},
    14: {"disciplineName": "Веб-программирование", "date": "2026-12-18T00:00:00"},
    15: {"disciplineName": "Физика", "date": "2026-12-19T00:00:00"},
}

# Заглушки пропусков: разные студенты, разные пары, в т.ч. несколько пар в один день
MOCK_ABSENCES: List[dict] = [
    {"student_id": 5, "pari_id": 4},
    {"student_id": 5, "pari_id": 14},
    {"student_id": 6, "pari_id": 3},
    {"student_id": 7, "pari_id": 15},
]

MOCK_LOGINS: Dict[str, int] = {
    "student1": 5,
    "student2": 6,
    "student3": 7,
}

# Заглушки AI-стилизации
MOCK_AI_CAUSE = "Занятие было пропущено по причине временной нетрудоспособности."
MOCK_AI_ACTIONS = "Студентом будет выполнен самостоятельный разбор пропущенного материала и оформление конспектов."
