-- Учебные начальные данные, не результаты исследования.
MERGE INTO SIMULTECH.soft_skills (id, name) KEY(id) VALUES
    (1, 'Коммуникация'),
    (2, 'Приоритизация'),
    (3, 'Критическое мышление'),
    (4, 'Работа в команде'),
    (5, 'Эмпатия');

MERGE INTO SIMULTECH.profession_soft_skills (profession, soft_skill_id, importance)
KEY(profession, soft_skill_id) VALUES
    ('product_manager', 1, 5),
    ('product_manager', 2, 5),
    ('product_manager', 3, 5),
    ('product_manager', 4, 4),
    ('product_manager', 5, 4);

MERGE INTO SIMULTECH.training_methods (id, soft_skill_id, description) KEY(id) VALUES
    (1, 1, 'Практиковать короткие презентации и собирать обратную связь.'),
    (2, 2, 'Сравнивать задачи по пользе для пользователя и затратам команды.'),
    (3, 3, 'Проверять гипотезы на данных и разбирать альтернативные объяснения.'),
    (4, 4, 'Проводить ретроспективы и договариваться о распределении задач.'),
    (5, 5, 'Проводить интервью с пользователями и тренировать активное слушание.');
