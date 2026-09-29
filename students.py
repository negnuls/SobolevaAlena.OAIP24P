import sqlite3

DB_NAME = "students.db"

def get_connection():
    return sqlite3.connect(DB_NAME)

def create_table(conn):
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            group_name TEXT NOT NULL,
            grade INTEGER NOT NULL,
            age INTEGER
        )
    """)
    conn.commit()

def seed_data(conn):
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM students")
    count = cursor.fetchone()[0]
    if count == 0:
        students = [
            ("Иванов Иван", "ИСП-101", 5, 18),
            ("Петров Пётр", "ИСП-101", 4, 19),
            ("Сидоров Алексей", "ИСП-102", 3, 20),
            ("Смирнова Анна", "ИСП-102", 5, 18),
            ("Кузнецов Максим", "ИСП-101", 4, 21),
        ]
        cursor.executemany(
            "INSERT INTO students (name, group_name, grade, age) VALUES (?, ?, ?, ?)",
            students,
        )
        conn.commit()
        print("Добавлены стартовые записи (5 студентов).")

def print_students(rows):
    if not rows:
        print("Записи не найдены.")
        return
    print("-" * 70)
    print(f"{'ID':<5}{'ФИО':<25}{'Группа':<15}{'Оценка':<10}{'Возраст':<10}")
    print("-" * 70)
    for row in rows:
        sid, name, group_name, grade, age = row
        age_str = str(age) if age is not None else "-"
        print(f"{sid:<5}{name:<25}{group_name:<15}{grade:<10}{age_str:<10}")
    print("-" * 70)

def show_all(conn):
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, group_name, grade, age FROM students ORDER BY id")
    print_students(cursor.fetchall())

def add_student(conn):
    name = input("Введите ФИО студента: ").strip()
    group_name = input("Введите группу: ").strip()
    grade = read_int("Введите оценку (2-5): ", 2, 5)
    age = read_int("Введите возраст: ", 1, 120)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO students (name, group_name, grade, age) VALUES (?, ?, ?, ?)",
        (name, group_name, grade, age),
    )
    conn.commit()
    print(f"Студент добавлен, ID = {cursor.lastrowid}")

def find_by_group(conn):
    group_name = input("Введите название группы: ").strip()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, name, group_name, grade, age FROM students WHERE group_name = ?",
        (group_name,),
    )
    print_students(cursor.fetchall())

def find_by_grade(conn):
    grade = read_int("Введите оценку (2-5): ", 2, 5)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, name, group_name, grade, age FROM students WHERE grade = ?",
        (grade,),
    )
    print_students(cursor.fetchall())

def update_grade(conn):
    sid = read_int("Введите ID студента: ", 1, 10**9)
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM students WHERE id = ?", (sid,))
    row = cursor.fetchone()
    if row is None:
        print("Студент с таким ID не найден.")
        return
    new_grade = read_int("Введите новую оценку (2-5): ", 2, 5)
    cursor.execute("UPDATE students SET grade = ? WHERE id = ?", (new_grade, sid))
    conn.commit()
    print(f"Оценка студента «{row[0]}» обновлена на {new_grade}.")

def delete_student(conn):
    sid = read_int("Введите ID студента для удаления: ", 1, 10**9)
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM students WHERE id = ?", (sid,))
    row = cursor.fetchone()
    if row is None:
        print("Студент с таким ID не найден.")
        return
    cursor.execute("DELETE FROM students WHERE id = ?", (sid,))
    conn.commit()
    print(f"Студент «{row[0]}» удалён.")
    print("\nОставшиеся студенты:")
    show_all(conn)

#доп задание
def find_older_than(conn):
    age = read_int("Введите возраст: ", 1, 120)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, name, group_name, grade, age FROM students WHERE age > ?",
        (age,),
    )
    print_students(cursor.fetchall())

def show_average_grade(conn):
    cursor = conn.cursor()
    cursor.execute("SELECT AVG(grade) FROM students")
    avg = cursor.fetchone()[0]
    if avg is None:
        print("Нет данных.")
    else:
        print(f"Средняя оценка всех студентов: {avg:.2f}")

def show_count_by_group(conn):
    cursor = conn.cursor()
    cursor.execute(
        "SELECT group_name, COUNT(*) FROM students GROUP BY group_name ORDER BY group_name"
    )
    rows = cursor.fetchall()
    if not rows:
        print("Нет данных.")
        return
    print("-" * 40)
    print(f"{'Группа':<20}{'Количество':<10}")
    print("-" * 40)
    for group_name, cnt in rows:
        print(f"{group_name:<20}{cnt:<10}")
    print("-" * 40)

def show_top_student(conn):
    cursor = conn.cursor()
    cursor.execute("""
            SELECT id, name, group_name, grade, age
            FROM students
            ORDER BY grade DESC, id ASC
            LIMIT 1
        """)
    row = cursor.fetchone()
    if row is None:
        print("Нет данных.")
    else:
        print("Студент с самой высокой оценкой:")
        print_students([row])

def read_int(prompt, min_value=None, max_value=None):
    while True:
        raw = input(prompt).strip()
        try:
            value = int(raw)
        except ValueError:
            print("Ошибка: введите целое число.")
            continue
        if min_value is not None and value < min_value:
            print(f"Ошибка: число должно быть не меньше {min_value}.")
            continue
        if max_value is not None and value > max_value:
            print(f"Ошибка: число должно быть не больше {max_value}.")
            continue
        return value
def print_menu():
    print("\nУчёт студентов:")
    print("1. Показать всех студентов")
    print("2. Добавить студента")
    print("3. Найти студентов по группе")
    print("4. Найти студентов по оценке")
    print("5. Изменить оценку")
    print("6. Удалить студента")
    print("Дополнительно:")
    print("7. Показать студентов старше указанного возраста")
    print("8. Показать среднюю оценку")
    print("9. Показать количество студентов в каждой группе")
    print("10. Показать студента с самой высокой оценкой")
    print("0. Выход")
def main():
    conn = get_connection()
    try:
        create_table(conn)
        seed_data(conn)

        actions = {
            "1": show_all,
            "2": add_student,
            "3": find_by_group,
            "4": find_by_grade,
            "5": update_grade,
            "6": delete_student,
            "7": find_older_than,
            "8": show_average_grade,
            "9": show_count_by_group,
            "10": show_top_student,
        }
        while True:
            print_menu()
            choice = input("Выберите пункт меню: ").strip()
            if choice == "0":
                print("Выход из программы.")
                break
            action = actions.get(choice)
            if action is None:
                print("Неверный пункт меню. Попробуйте снова.")
                continue
            try:
                action(conn)
            except sqlite3.Error as e:
                print(f"Ошибка базы данных: {e}")
    finally:
        conn.close()
if __name__ == "__main__":
    main()