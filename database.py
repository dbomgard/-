import sqlite3
import json
from typing import List, Tuple, Optional
from datetime import datetime

class Database:
    """Класс для работы с базой данных."""

    def __init__(self, db_name: str = "students.db"):
        """Инициализация соединения с базой данных."""
        self.conn = sqlite3.connect(db_name)
        self.conn.execute("PRAGMA foreign_keys = ON")
        self.cursor = self.conn.cursor()
        self.create_tables()
    
    def create_tables(self) -> None:
        """Создание таблиц базы данных."""
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS groups (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                enrollment_year INTEGER NOT NULL,
                group_number TEXT NOT NULL,
                subgroup_number INTEGER NOT NULL,
                education_form TEXT NOT NULL CHECK(education_form IN ('Очная', 'Заочная')),
                UNIQUE(enrollment_year, group_number, subgroup_number, education_form)
            )
        """)
        
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                group_id INTEGER NOT NULL,
                vk_link TEXT,
                git_link TEXT,
                achievements TEXT DEFAULT '[]',  -- JSON список достижений
                FOREIGN KEY (group_id) REFERENCES groups (id) ON DELETE CASCADE
            )
        """)
   
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS works (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL UNIQUE
            )
        """)
        
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS grades (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                work_id INTEGER NOT NULL,
                student_id INTEGER NOT NULL,
                grade INTEGER CHECK(grade >= 0 AND grade <= 100),
                submission_date TEXT NOT NULL,
                FOREIGN KEY (work_id) REFERENCES works (id) ON DELETE CASCADE,
                FOREIGN KEY (student_id) REFERENCES students (id) ON DELETE CASCADE,
                UNIQUE(work_id, student_id)
            )
        """)
        
        self.conn.commit()
    
    def recreate_tables_with_cascade(self) -> None:
        self.cursor.execute("PRAGMA foreign_keys = OFF")
        
        self.cursor.execute("DROP TABLE IF EXISTS grades")
        self.cursor.execute("DROP TABLE IF EXISTS students")
        self.cursor.execute("DROP TABLE IF EXISTS works")
        self.cursor.execute("DROP TABLE IF EXISTS groups")
        
        self.cursor.execute("PRAGMA foreign_keys = ON")
        
        self.create_tables()
        
    def add_group(self, year: int, group_num: str, subgroup: int, edu_form: str) -> Tuple[bool, str]:
        """Добавление новой группы."""
        try:
            self.cursor.execute(
                """INSERT INTO groups (enrollment_year, group_number, subgroup_number, education_form) 
                   VALUES (?, ?, ?, ?)""",
                (year, group_num, subgroup, edu_form)
            )
            self.conn.commit()
            return True, "Группа успешно добавлена"
        except sqlite3.IntegrityError:
            return False, "Группа уже существует"
        except sqlite3.Error as e:
            return False, f"Ошибка: {str(e)}"
    
    def add_student(self, name: str, group_id: int, vk: str = "", git: str = "") -> Tuple[bool, str]:
        """Добавление нового студента."""
        try:
            self.cursor.execute(
                """INSERT INTO students (full_name, group_id, vk_link, git_link, achievements)
                   VALUES (?, ?, ?, ?, ?)""",
                (name, group_id, vk, git, '[]')  
            )
            self.conn.commit()
            return True, "Студент успешно добавлен"
        except sqlite3.Error as e:
            return False, f"Ошибка: {str(e)}"
    
    def add_work(self, title: str) -> Tuple[bool, str]:
        """Добавление практической работы."""
        try:
            self.cursor.execute(
                "INSERT INTO works (title) VALUES (?)",
                (title,)
            )
            self.conn.commit()
            return True, "Работа успешно добавлена"
        except sqlite3.IntegrityError:
            return False, "Работа с таким названием уже существует"
        except sqlite3.Error as e:
            return False, f"Ошибка: {str(e)}"
    
    def add_grade(self, work_id: int, student_id: int, grade: int, date: str) -> Tuple[bool, str]:
        """Добавление оценки."""
        try:
            self.cursor.execute(
                """INSERT INTO grades (work_id, student_id, grade, submission_date)
                   VALUES (?, ?, ?, ?)""",
                (work_id, student_id, grade, date)
            )
            self.conn.commit()
            return True, "Оценка успешно выставлена"
        except sqlite3.IntegrityError:
            self.cursor.execute(
                """UPDATE grades SET grade = ?, submission_date = ?
                   WHERE work_id = ? AND student_id = ?""",
                (grade, date, work_id, student_id)
            )
            self.conn.commit()
            return True, "Оценка успешно обновлена"
        except sqlite3.Error as e:
            return False, f"Ошибка: {str(e)}"
    
    def add_achievement(self, student_id: int, title: str) -> Tuple[bool, str]:
        """Добавление достижения студента."""
        try:
            self.cursor.execute("SELECT achievements FROM students WHERE id = ?", (student_id,))
            result = self.cursor.fetchone()
            
            if result and result[0]:
                achievements = json.loads(result[0])
            else:
                achievements = []
            
            new_achievement = {
                "title": title,
                "created_date": datetime.now().strftime("%Y-%m-%d")
            }
            achievements.append(new_achievement)
            
            self.cursor.execute(
                "UPDATE students SET achievements = ? WHERE id = ?",
                (json.dumps(achievements, ensure_ascii=False), student_id)
            )
            self.conn.commit()
            return True, "Достижение успешно добавлено"
        except (sqlite3.Error, json.JSONDecodeError) as e:
            return False, f"Ошибка: {str(e)}"
    
    def get_groups_by_form(self, edu_form: Optional[str] = None) -> List[Tuple]:
        """Получение списка групп (опционально по форме обучения)."""
        if edu_form:
            self.cursor.execute("""
                SELECT g.id, g.enrollment_year, g.group_number, g.subgroup_number,
                       g.education_form, COUNT(s.id) as student_count
                FROM groups g
                LEFT JOIN students s ON g.id = s.group_id
                WHERE g.education_form = ?
                GROUP BY g.id
                ORDER BY g.enrollment_year DESC, g.group_number, g.subgroup_number
            """, (edu_form,))
        else:
            self.cursor.execute("""
                SELECT g.id, g.enrollment_year, g.group_number, g.subgroup_number,
                       g.education_form, COUNT(s.id) as student_count
                FROM groups g
                LEFT JOIN students s ON g.id = s.group_id
                GROUP BY g.id
                ORDER BY g.education_form, g.enrollment_year DESC, g.group_number, g.subgroup_number
            """)
        return self.cursor.fetchall()
    
    def get_all_groups(self) -> List[Tuple]:
        """Получение всех групп для выпадающего списка."""
        self.cursor.execute("""
            SELECT g.id, g.enrollment_year, g.group_number, g.subgroup_number, g.education_form,
                   COUNT(s.id) as student_count
            FROM groups g
            LEFT JOIN students s ON g.id = s.group_id
            GROUP BY g.id
            ORDER BY g.education_form, g.enrollment_year DESC, g.group_number, g.subgroup_number
        """)
        return self.cursor.fetchall()
    
    def get_students(self, group_id: Optional[int] = None) -> List[Tuple]:
        """Получение списка студентов (опционально по группе)."""
        if group_id:
            self.cursor.execute("""
                SELECT s.id, s.full_name, s.vk_link, s.git_link, s.achievements,
                       g.enrollment_year, g.group_number, g.subgroup_number, g.education_form
                FROM students s
                JOIN groups g ON s.group_id = g.id
                WHERE s.group_id = ?
                ORDER BY s.full_name
            """, (group_id,))
        else:
            self.cursor.execute("""
                SELECT s.id, s.full_name, s.vk_link, s.git_link, s.achievements,
                       g.enrollment_year, g.group_number, g.subgroup_number, g.education_form
                FROM students s
                JOIN groups g ON s.group_id = g.id
                ORDER BY g.education_form, g.enrollment_year DESC, g.group_number, s.full_name
            """)
        students = self.cursor.fetchall()
        
        result = []
        for student in students:
            (s_id, name, vk, git, achievements_json, year, group_num, subgroup, edu_form) = student
            
            if achievements_json:
                achievements = json.loads(achievements_json)
                achievements_count = len(achievements)
            else:
                achievements_count = 0
            
            result.append((s_id, name, vk, git, year, group_num, subgroup, edu_form, achievements_count))
        
        return result
    
    def get_works(self) -> List[Tuple]:
        """Получение списка практических работ."""
        self.cursor.execute("SELECT id, title FROM works ORDER BY id")
        return self.cursor.fetchall()
    
    def get_student_grades(self, student_id: int) -> List[Tuple]:
        """Получение оценок студента."""
        self.cursor.execute("""
            SELECT w.title, g.grade, g.submission_date
            FROM grades g
            JOIN works w ON g.work_id = w.id
            WHERE g.student_id = ?
            ORDER BY w.id
        """, (student_id,))
        return self.cursor.fetchall()
    
    def get_student_grades_count(self, student_id: int) -> int:
        """Получение количества оценок студента."""
        self.cursor.execute("SELECT COUNT(*) FROM grades WHERE student_id = ?", (student_id,))
        result = self.cursor.fetchone()
        return result[0] if result else 0
    
    def get_student_achievements(self, student_id: int) -> List[Tuple]:
        """Получение достижений студента."""
        self.cursor.execute("SELECT achievements FROM students WHERE id = ?", (student_id,))
        result = self.cursor.fetchone()
        
        if not result or not result[0]:
            return []
        
        try:
            achievements_data = json.loads(result[0])
            return [(i, ach["title"], ach["created_date"]) for i, ach in enumerate(achievements_data)]
        except json.JSONDecodeError:
            return []
    
    def get_work_grades_count(self, work_id: int) -> int:
        """Получение количества оценок за работу."""
        self.cursor.execute("SELECT COUNT(*) FROM grades WHERE work_id = ?", (work_id,))
        result = self.cursor.fetchone()
        return result[0] if result else 0
    
    def get_group_students_count(self, group_id: int) -> int:
        """Получение количества студентов в группе."""
        self.cursor.execute("SELECT COUNT(*) FROM students WHERE group_id = ?", (group_id,))
        result = self.cursor.fetchone()
        return result[0] if result else 0
    
    def get_group_students_grades_count(self, group_id: int) -> int:
        """Получение количества оценок всех студентов группы."""
        self.cursor.execute("""
            SELECT COUNT(*) 
            FROM grades g
            JOIN students s ON g.student_id = s.id
            WHERE s.group_id = ?
        """, (group_id,))
        result = self.cursor.fetchone()
        return result[0] if result else 0
    
    def get_student_average(self, student_id: int) -> float:
        """Расчёт среднего балла студента."""
        self.cursor.execute(
            "SELECT AVG(grade) FROM grades WHERE student_id = ? AND grade IS NOT NULL",
            (student_id,)
        )
        result = self.cursor.fetchone()
        return result[0] if result[0] is not None else 0.0
    
    def get_student_achievements_count(self, student_id: int) -> int:
        """Получение количества достижений студента."""
        self.cursor.execute("SELECT achievements FROM students WHERE id = ?", (student_id,))
        result = self.cursor.fetchone()
        
        if not result or not result[0]:
            return 0
        
        try:
            achievements = json.loads(result[0])
            return len(achievements)
        except json.JSONDecodeError:
            return 0
    
    def delete_student(self, student_id: int) -> Tuple[bool, str]:
        """Удаление студента."""
        try:
            self.cursor.execute("SELECT full_name FROM students WHERE id = ?", (student_id,))
            student_name_result = self.cursor.fetchone()
            student_name = student_name_result[0] if student_name_result else "неизвестный студент"

            grades_count = self.get_student_grades_count(student_id)
            
            achievements_count = self.get_student_achievements_count(student_id)
            
            self.cursor.execute("DELETE FROM students WHERE id = ?", (student_id,))
            self.conn.commit()
            return True, f"Студент '{student_name}', {grades_count} его оценок и {achievements_count} достижений успешно удалены"
        except sqlite3.Error as e:
            return False, f"Ошибка: {str(e)}"
    
    def delete_achievement(self, student_id: int, achievement_index: int) -> Tuple[bool, str]:
        """Удаление достижения по индексу."""
        try:
            self.cursor.execute("SELECT achievements FROM students WHERE id = ?", (student_id,))
            result = self.cursor.fetchone()
            
            if not result or not result[0]:
                return False, "Достижения не найдены"
            
            achievements = json.loads(result[0])
            
            if achievement_index < 0 or achievement_index >= len(achievements):
                return False, "Неверный индекс достижения"

            removed_achievement = achievements.pop(achievement_index)
            
            self.cursor.execute(
                "UPDATE students SET achievements = ? WHERE id = ?",
                (json.dumps(achievements, ensure_ascii=False), student_id)
            )
            self.conn.commit()
            
            return True, f"Достижение '{removed_achievement['title']}' успешно удалено"
        except (sqlite3.Error, json.JSONDecodeError, IndexError) as e:
            return False, f"Ошибка: {str(e)}"
    
    def delete_group(self, group_id: int) -> Tuple[bool, str]:
        """Удаление группы вместе со всеми студентами и их оценками."""
        try:
            self.cursor.execute("""
                SELECT enrollment_year, group_number, subgroup_number, education_form 
                FROM groups WHERE id = ?
            """, (group_id,))
            group_info = self.cursor.fetchone()
            
            if not group_info:
                return False, "Группа не найдена"
            
            year, group_num, subgroup, edu_form = group_info
            
            students_count = self.get_group_students_count(group_id)
            
            grades_count = self.get_group_students_grades_count(group_id)
            
            self.cursor.execute("DELETE FROM groups WHERE id = ?", (group_id,))
            self.conn.commit()
            
            return True, f"Группа {year}-{group_num}/{subgroup} ({edu_form}), {students_count} студентов, {grades_count} оценок и все достижения успешно удалены"
        except sqlite3.Error as e:
            if "foreign key" in str(e).lower():
                return False, "Ошибка внешнего ключа. Возможно, база данных создана без поддержки каскадного удаления."
            return False, f"Ошибка: {str(e)}"
    
    def delete_work(self, work_id: int) -> Tuple[bool, str]:
        """Удаление практической работы вместе со всеми оценками за неё."""
        try:
            self.cursor.execute("SELECT title FROM works WHERE id = ?", (work_id,))
            work_info = self.cursor.fetchone()
            
            if not work_info:
                return False, "Работа не найдена"
            
            work_title = work_info[0]
            
            grade_count = self.get_work_grades_count(work_id)
            
            self.cursor.execute("DELETE FROM works WHERE id = ?", (work_id,))
            self.conn.commit()
            
            return True, f"Работа '{work_title}' и {grade_count} оценок за неё успешно удалены"
        except sqlite3.Error as e:
            return False, f"Ошибка: {str(e)}"
    
    def close(self) -> None:
        """Закрытие соединения с базой данных."""
        self.conn.close()