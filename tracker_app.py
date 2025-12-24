import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from typing import Optional
from database import Database


class TrackerApp:
    """Главное приложение для учёта успеваемости."""
    
    def __init__(self):
        """Инициализация приложения."""
        self.db = Database()
        self.root = tk.Tk()
        self.root.title("Учёт успеваемости студентов")
        self.root.geometry("1200x700")
        
        self.setup_ui()
        self.load_data()

    def setup_ui(self) -> None:
        """Настройка пользовательского интерфейса"""
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(1, weight=1)
        
        control_frame = ttk.Frame(main_frame)
        control_frame.grid(row=0, column=0, columnspan=2, pady=(0, 10), sticky=(tk.W, tk.E))
        
        ttk.Button(control_frame, text="Добавить группу", 
                  command=self.add_group_dialog).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="Добавить студента", 
                  command=self.add_student_dialog).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="Добавить работу", 
                  command=self.add_work_dialog).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="Выставить оценку", 
                  command=self.add_grade_dialog).pack(side=tk.LEFT, padx=5)
        
        view_frame = ttk.Frame(main_frame)
        view_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 10))
        
        self.groups_notebook = ttk.Notebook(view_frame)
        self.groups_notebook.pack(fill=tk.BOTH, expand=True)
        
        self.fulltime_frame = ttk.Frame(self.groups_notebook)
        self.groups_notebook.add(self.fulltime_frame, text="Очная форма")
        
        ttk.Label(self.fulltime_frame, text="Очные группы:").pack(anchor=tk.W, pady=(5, 0))
        
        self.fulltime_listbox = tk.Listbox(self.fulltime_frame, height=10, width=30)
        self.fulltime_listbox.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.fulltime_listbox.bind('<<ListboxSelect>>', lambda e: self.on_group_select('fulltime'))
        
        ttk.Button(self.fulltime_frame, text="Удалить группу", 
                  command=self.delete_fulltime_group).pack(pady=5)
        
        self.parttime_frame = ttk.Frame(self.groups_notebook)
        self.groups_notebook.add(self.parttime_frame, text="Заочная форма")
        
        ttk.Label(self.parttime_frame, text="Заочные группы:").pack(anchor=tk.W, pady=(5, 0))
        
        self.parttime_listbox = tk.Listbox(self.parttime_frame, height=10, width=30)
        self.parttime_listbox.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.parttime_listbox.bind('<<ListboxSelect>>', lambda e: self.on_group_select('parttime'))
        
        ttk.Button(self.parttime_frame, text="Удалить группу", 
                  command=self.delete_parttime_group).pack(pady=5)
        
        self.works_frame = ttk.Frame(self.groups_notebook)
        self.groups_notebook.add(self.works_frame, text="Работы")
        
        ttk.Label(self.works_frame, text="Практические работы:").pack(anchor=tk.W, pady=(5, 0))
        
        self.works_listbox = tk.Listbox(self.works_frame, height=10, width=30)
        self.works_listbox.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        ttk.Button(self.works_frame, text="Удалить работу", 
                  command=self.delete_work).pack(pady=5)
        
        table_frame = ttk.Frame(main_frame)
        table_frame.grid(row=1, column=1, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        self.table_label = ttk.Label(table_frame, text="Все студенты", font=('Arial', 12, 'bold'))
        self.table_label.pack(anchor=tk.W, pady=(0, 5))
        
        columns = ("ФИО", "Группа", "Форма обучения", "Средний балл", "Достижения", "ВК", "Git")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=20)
        
        self.tree.heading("ФИО", text="ФИО", command=lambda: self.sort_by_column("ФИО"))
        self.tree.heading("Группа", text="Группа", command=lambda: self.sort_by_column("Группа"))
        self.tree.heading("Форма обучения", text="Форма обучения")
        self.tree.heading("Средний балл", text="Средний балл", 
                         command=lambda: self.sort_by_column("Средний балл"))
        self.tree.heading("Достижения", text="Достижения", 
                         command=lambda: self.sort_by_column("Достижения"))
        self.tree.heading("ВК", text="ВК")
        self.tree.heading("Git", text="Git")
        
        self.tree.column("ФИО", width=200)
        self.tree.column("Группа", width=100)
        self.tree.column("Форма обучения", width=120)
        self.tree.column("Средний балл", width=100)
        self.tree.column("Достижения", width=100)
        self.tree.column("ВК", width=120)
        self.tree.column("Git", width=120)
        
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.tree.bind('<Double-Button-1>', self.on_student_double_click)
        
        button_frame = ttk.Frame(table_frame)
        button_frame.pack(fill=tk.X, pady=(5, 0))
        
        ttk.Button(button_frame, text="Удалить студента", 
                  command=self.delete_student).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Показать оценки и достижения", 
                  command=self.show_student_details).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Обновить", 
                  command=self.load_data).pack(side=tk.LEFT, padx=5)
        
        self.status_var = tk.StringVar()
        self.status_var.set("Готово")
        status_label = ttk.Label(main_frame, textvariable=self.status_var, 
                                relief=tk.SUNKEN, anchor=tk.W)
        status_label.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(10, 0))
    
    def show_status(self, message: str) -> None:
        """Показать сообщение в статусной строке."""
        self.status_var.set(message)
        self.root.after(3000, lambda: self.status_var.set("Готово"))
        
    def load_data(self) -> None:
        """Загрузка данных в интерфейс."""
        try:
            self.fulltime_listbox.delete(0, tk.END)
            self.parttime_listbox.delete(0, tk.END)
            
            fulltime_groups = self.db.get_groups_by_form('Очная')
            for group in fulltime_groups:
                group_id, year, num, subgroup, edu_form, count = group
                self.fulltime_listbox.insert(
                    tk.END, 
                    f"{year}-{num}/{subgroup} ({count} студентов)"
                )
            
            parttime_groups = self.db.get_groups_by_form('Заочная')
            for group in parttime_groups:
                group_id, year, num, subgroup, edu_form, count = group
                self.parttime_listbox.insert(
                    tk.END, 
                    f"{year}-{num}/{subgroup} ({count} студентов)"
                )
            
            self.load_works()
            
            self.load_students()
            self.show_status("Данные обновлены")
        except Exception as e:
            self.show_status(f"Ошибка загрузки данных: {str(e)}")
    
    def load_works(self) -> None:
        """Загрузка списка практических работ."""
        self.works_listbox.delete(0, tk.END)
        works = self.db.get_works()
        for work in works:
            work_id, title = work
            grade_count = self.db.get_work_grades_count(work_id)
            display_text = f"{title} - {grade_count} оценок"
            self.works_listbox.insert(tk.END, display_text)
    
    def load_students(self, group_id: Optional[int] = None) -> None:
        """Загрузка студентов в таблицу."""
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        students = self.db.get_students(group_id)
        
        for student in students:
            student_id, name, vk, git, year, group_num, subgroup, edu_form, achievements_count = student
            avg_grade = self.db.get_student_average(student_id)
            
            self.tree.insert("", tk.END, iid=student_id, values=(
                name,
                f"{year}-{group_num}/{subgroup}",
                edu_form,
                f"{avg_grade:.2f}",
                f"{achievements_count}",
                vk if vk else "-",
                git if git else "-"
            ))
    
    def on_group_select(self, form_type: str) -> None:
        """Обработка выбора группы."""
        if form_type == 'fulltime':
            listbox = self.fulltime_listbox
            groups = self.db.get_groups_by_form('Очная')
        else:
            listbox = self.parttime_listbox
            groups = self.db.get_groups_by_form('Заочная')
        
        selection = listbox.curselection()
        if selection:
            index = selection[0]
            if index < len(groups):
                group_id, year, num, subgroup, edu_form, count = groups[index]
                self.table_label.config(
                    text=f"Группа: {year}-{num}/{subgroup} ({edu_form})"
                )
                self.load_students(group_id)
    
    def sort_by_column(self, column: str) -> None:
        """Сортировка таблицы"""
        items = [(self.tree.set(child, column), child) for child in self.tree.get_children('')]
        
        if column == "Средний балл":
            items.sort(key=lambda x: float(x[0]), reverse=True)
        elif column == "Достижения":
            items.sort(key=lambda x: int(x[0]), reverse=True)
        else:
            items.sort()
        
        for index, (_, child) in enumerate(items):
            self.tree.move(child, '', index)
        
        self.show_status(f"Отсортировано по: {column}")
    
    def add_group_dialog(self) -> None:
        """Диалог добавления новой группы."""
        dialog = tk.Toplevel(self.root)
        dialog.title("Добавить группу")
        dialog.geometry("300x250")
        dialog.transient(self.root)
        dialog.grab_set()
        
        ttk.Label(dialog, text="Год зачисления:").pack(pady=(10, 0))
        year_entry = ttk.Entry(dialog)
        year_entry.pack(pady=5)
        year_entry.insert(0, str(datetime.now().year))
        
        ttk.Label(dialog, text="Номер группы:").pack()
        group_entry = ttk.Entry(dialog)
        group_entry.pack(pady=5)
        
        ttk.Label(dialog, text="Номер подгруппы:").pack()
        subgroup_entry = ttk.Entry(dialog)
        subgroup_entry.pack(pady=5)
        subgroup_entry.insert(0, "1")
        
        ttk.Label(dialog, text="Форма обучения:").pack()
        form_var = tk.StringVar(value="Очная")
        form_combo = ttk.Combobox(dialog, textvariable=form_var, 
                                 values=["Очная", "Заочная"], 
                                 state="readonly")
        form_combo.pack(pady=5)

        def save_group() -> None:
            try:
                year = int(year_entry.get())
                group_num = group_entry.get().strip()
                subgroup = int(subgroup_entry.get())
                edu_form = form_var.get()

                if not group_num:
                    self.show_status("Ошибка: Введите номер группы")
                    return
                
                success, message = self.db.add_group(year, group_num, subgroup, edu_form)

                if success:
                    self.show_status(message)
                    self.load_data()
                    dialog.destroy()
                else:
                    self.show_status(message)
                    
            except ValueError:
                self.show_status("Ошибка: Некорректные данные")
        
        ttk.Button(dialog, text="Сохранить", command=save_group).pack(pady=10)
    
    def add_student_dialog(self) -> None:
        """Диалог добавления нового студента."""
        dialog = tk.Toplevel(self.root)
        dialog.title("Добавить студента")
        dialog.geometry("400x300")
        dialog.transient(self.root)
        dialog.grab_set()
        
        main_frame = ttk.Frame(dialog)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        ttk.Label(main_frame, text="ФИО студента:").pack(anchor=tk.W, pady=(0, 5))
        name_entry = ttk.Entry(main_frame, width=40)
        name_entry.pack(fill=tk.X, pady=(0, 15))
        
        ttk.Label(main_frame, text="Выберите группу:").pack(anchor=tk.W, pady=(0, 5))
        
        all_groups = self.db.get_all_groups()
        
        if not all_groups:
            self.show_status("Ошибка: Сначала создайте группу")
            dialog.destroy()
            return
        
        group_display_list = []
        self.group_options = {}
        
        for group in all_groups:
            group_id, year, group_num, subgroup, edu_form, count = group
            display_text = f"{year}-{group_num}/{subgroup} ({edu_form}) - {count} студентов"
            group_display_list.append(display_text)
            self.group_options[display_text] = group_id
        
        group_var = tk.StringVar()
        group_combo = ttk.Combobox(main_frame, textvariable=group_var, 
                                  values=group_display_list, state="readonly", width=40)
        group_combo.pack(fill=tk.X, pady=(0, 15))
        group_combo.current(0)
        
        ttk.Label(main_frame, text="Ссылка ВК (необязательно):").pack(anchor=tk.W, pady=(0, 5))
        vk_entry = ttk.Entry(main_frame, width=40)
        vk_entry.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(main_frame, text="Ссылка Git (необязательно):").pack(anchor=tk.W, pady=(0, 5))
        git_entry = ttk.Entry(main_frame, width=40)
        git_entry.pack(fill=tk.X, pady=(0, 10))
        
        def save_student() -> None:
            name = name_entry.get().strip()
            if not name:
                self.show_status("Ошибка: Введите ФИО студента")
                return
            
            selected_display = group_var.get()
            if not selected_display:
                self.show_status("Ошибка: Выберите группу")
                return
            
            group_id = self.group_options.get(selected_display)
            if not group_id:
                self.show_status("Ошибка: Некорректная группа")
                return
            
            success, message = self.db.add_student(
                name, group_id,
                vk_entry.get().strip(),
                git_entry.get().strip()
            )
            
            if success:
                self.show_status(message)
                self.load_data()
                dialog.destroy()
            else:
                self.show_status(message)

        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Button(button_frame, text="Сохранить", command=save_student).pack(side=tk.RIGHT, padx=5)
        ttk.Button(button_frame, text="Отмена", command=dialog.destroy).pack(side=tk.RIGHT, padx=5)
    
    def add_work_dialog(self) -> None:
        """Диалог добавления практической работы."""
        dialog = tk.Toplevel(self.root)
        dialog.title("Добавить практическую работу")
        dialog.geometry("300x150")
        dialog.transient(self.root)
        dialog.grab_set()
        
        ttk.Label(dialog, text="Название работы:").pack(pady=(20, 0))
        title_entry = ttk.Entry(dialog, width=40)
        title_entry.pack(pady=10)
        
        def save_work() -> None:
            title = title_entry.get().strip()
            if not title:
                self.show_status("Ошибка: Введите название работы")
                return
            
            success, message = self.db.add_work(title)
            
            if success:
                self.show_status(message)
                self.load_works()
                dialog.destroy()
            else:
                self.show_status(message)
        
        ttk.Button(dialog, text="Сохранить", command=save_work).pack(pady=10)
    
    def add_grade_dialog(self) -> None:
        """Диалог выставления оценки."""
        dialog = tk.Toplevel(self.root)
        dialog.title("Выставить оценку")
        dialog.geometry("400x300")
        dialog.transient(self.root)
        dialog.grab_set()
        
        students = self.db.get_students()
        works = self.db.get_works()
        
        if not students:
            self.show_status("Ошибка: Нет студентов")
            dialog.destroy()
            return
        
        if not works:
            self.show_status("Ошибка: Сначала создайте практическую работу")
            dialog.destroy()
            return
        
        ttk.Label(dialog, text="Студент:").pack(pady=(10, 0))
        student_var = tk.StringVar()
        student_combo = ttk.Combobox(dialog, textvariable=student_var, state="readonly")
        student_combo['values'] = [f"{s[1]} ({s[4]}-{s[5]}/{s[6]})" for s in students]
        student_combo.current(0)
        student_combo.pack(pady=5)
        
        ttk.Label(dialog, text="Работа:").pack()
        work_var = tk.StringVar()
        work_combo = ttk.Combobox(dialog, textvariable=work_var, state="readonly")
        work_combo['values'] = [w[1] for w in works]
        work_combo.current(0)
        work_combo.pack(pady=5)
        
        ttk.Label(dialog, text="Оценка (0-100):").pack()
        grade_var = tk.StringVar()
        grade_entry = ttk.Entry(dialog, textvariable=grade_var, width=10)
        grade_entry.pack(pady=5)
        grade_entry.insert(0, "0")
        
        ttk.Label(dialog, text="Дата сдачи (ГГГГ-ММ-ДД):").pack()
        date_var = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
        date_entry = ttk.Entry(dialog, textvariable=date_var, width=15)
        date_entry.pack(pady=5)
        
        def save_grade() -> None:
            try:
                student_idx = student_combo.current()
                work_idx = work_combo.current()
                
                student_id = students[student_idx][0]
                work_id = works[work_idx][0]
                grade = int(grade_var.get())
                date = date_var.get()
                
                if not (0 <= grade <= 100):
                    self.show_status("Ошибка: Оценка должна быть от 0 до 100")
                    return
                
                datetime.strptime(date, "%Y-%m-%d")
                
                success, message = self.db.add_grade(work_id, student_id, grade, date)
                
                if success:
                    self.show_status(message)
                    self.load_data()
                    dialog.destroy()
                else:
                    self.show_status(message)
                    
            except ValueError as e:
                self.show_status(f"Ошибка: Некорректные данные: {e}")
        
        ttk.Button(dialog, text="Сохранить", command=save_grade).pack(pady=10)
    
    def delete_student(self) -> None:
        """Удаление выбранного студента."""
        selection = self.tree.selection()
        if not selection:
            self.show_status("Внимание: Выберите студента")
            return
        
        student_id = int(selection[0])
        student_name = self.tree.item(student_id)['values'][0]
        
        if messagebox.askyesno("Подтверждение удаления", 
                              f"Вы уверены, что хотите удалить студента {student_name}?\nВсе его оценки и достижения также будут удалены."):
            success, message = self.db.delete_student(student_id)
            self.show_status(message)
            if success:
                self.load_data()
    
    def delete_fulltime_group(self) -> None:
        """Удаление выбранной группы из очной формы."""
        selection = self.fulltime_listbox.curselection()
        if not selection:
            self.show_status("Внимание: Выберите группу")
            return
        
        groups = self.db.get_groups_by_form('Очная')
        index = selection[0]
        if index >= len(groups):
            return
        
        group_id, year, num, subgroup, edu_form, count = groups[index]
        
        grades_count = self.db.get_group_students_grades_count(group_id)
        
        if messagebox.askyesno("Подтверждение удаления", 
                              f"Вы уверены, что хотите удалить группу {year}-{num}/{subgroup}?\n"
                              f"Это приведет к удалению:\n"
                              f"- Группы\n"
                              f"- {count} студентов\n"
                              f"- {grades_count} оценок всех студентов группы\n"
                              f"- Всех достижений студентов группы"):
            success, message = self.db.delete_group(group_id)
            self.show_status(message)
            if success:
                self.load_data()
    
    def delete_parttime_group(self) -> None:
        """Удаление выбранной группы из заочной формы."""
        selection = self.parttime_listbox.curselection()
        if not selection:
            self.show_status("Внимание: Выберите группу")
            return
        
        groups = self.db.get_groups_by_form('Заочная')
        index = selection[0]
        if index >= len(groups):
            return
        
        group_id, year, num, subgroup, edu_form, count = groups[index]
        
        grades_count = self.db.get_group_students_grades_count(group_id)
        
        if messagebox.askyesno("Подтверждение удаления", 
                              f"Вы уверены, что хотите удалить группу {year}-{num}/{subgroup}?\n"
                              f"Это приведет к удалению:\n"
                              f"- Группы\n"
                              f"- {count} студентов\n"
                              f"- {grades_count} оценок всех студентов группы\n"
                              f"- Всех достижений студентов группы"):
            success, message = self.db.delete_group(group_id)
            self.show_status(message)
            if success:
                self.load_data()
    
    def delete_work(self) -> None:
        """Удаление выбранной работы вместе со всеми оценками за неё."""
        selection = self.works_listbox.curselection()
        if not selection:
            self.show_status("Внимание: Выберите работу")
            return
        
        index = selection[0]
        works = self.db.get_works()
        if index >= len(works):
            return
        
        work_id, title = works[index]
        
        grade_count = self.db.get_work_grades_count(work_id)
        
        if messagebox.askyesno("Подтверждение удаления", 
                              f"Вы уверены, что хотите удалить работу '{title}'?\n"
                              f"Будет удалено {grade_count} оценок за эту работу."):
            success, message = self.db.delete_work(work_id)
            self.show_status(message)
            if success:
                self.load_works()  
                self.load_data() 
    
    def show_student_details(self) -> None:
        """Показать оценки и достижения выбранного студента."""
        selection = self.tree.selection()
        if not selection:
            self.show_status("Внимание: Выберите студента")
            return
        
        student_id = int(selection[0])
        self.show_student_grades_and_achievements(student_id)
    
    def show_student_grades_and_achievements(self, student_id: int) -> None:
        """Показать оценки и достижения конкретного студента."""
        student_name = self.tree.item(student_id)['values'][0]
        
        grades = self.db.get_student_grades(student_id)
        achievements = self.db.get_student_achievements(student_id)
        avg_grade = self.db.get_student_average(student_id)
        achievements_count = self.db.get_student_achievements_count(student_id)
        grades_count = self.db.get_student_grades_count(student_id)
        
        dialog = tk.Toplevel(self.root)
        dialog.title(f"Информация о студенте: {student_name}")
        dialog.geometry("600x500")
        
        notebook = ttk.Notebook(dialog)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        header_frame = ttk.Frame(dialog)
        header_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(header_frame, text=f"Студент: {student_name}", 
                 font=('Arial', 12, 'bold')).pack()
        
        stats_frame = ttk.Frame(header_frame)
        stats_frame.pack(fill=tk.X, pady=5)
        
        stats_row1 = ttk.Frame(stats_frame)
        stats_row1.pack(fill=tk.X)
        
        ttk.Label(stats_row1, text=f"Средний балл: {avg_grade:.2f}", 
                 font=('Arial', 10)).pack(side=tk.LEFT, padx=10)
        ttk.Label(stats_row1, text=f"Достижения: {achievements_count}",
                 font=('Arial', 10)).pack(side=tk.LEFT, padx=10)
        
        stats_row2 = ttk.Frame(stats_frame)
        stats_row2.pack(fill=tk.X, pady=5)
        
        ttk.Label(stats_row2, text=f"Сдано работ: {grades_count}",
                 font=('Arial', 10)).pack(side=tk.LEFT, padx=10)
        
        grades_frame = ttk.Frame(notebook)
        notebook.add(grades_frame, text="Оценки")
        
        grades_header = ttk.Frame(grades_frame)
        grades_header.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Label(grades_header, text=f"Оценки студента ({grades_count} работ):", 
                 font=('Arial', 10, 'bold')).pack()
        
        columns_grades = ("Работа", "Оценка", "Дата сдачи")
        tree_grades = ttk.Treeview(grades_frame, columns=columns_grades, show="headings", height=10)
        
        for col in columns_grades:
            tree_grades.heading(col, text=col)
            tree_grades.column(col, width=150)
        
        for grade in grades:
            tree_grades.insert("", tk.END, values=grade)
        
        scrollbar_grades = ttk.Scrollbar(grades_frame, orient=tk.VERTICAL, command=tree_grades.yview)
        tree_grades.configure(yscrollcommand=scrollbar_grades.set)
        
        tree_grades.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        scrollbar_grades.pack(side=tk.RIGHT, fill=tk.Y, pady=5)
        
        achievements_frame = ttk.Frame(notebook)
        notebook.add(achievements_frame, text="Достижения")
        
        achievements_header = ttk.Frame(achievements_frame)
        achievements_header.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Label(achievements_header, text=f"Достижения студента ({achievements_count}):", 
                 font=('Arial', 10, 'bold')).pack()
        
        columns_achievements = ("№", "Название", "Дата добавления")
        tree_achievements = ttk.Treeview(achievements_frame, columns=columns_achievements, show="headings", height=10)
        
        for col in columns_achievements:
            tree_achievements.heading(col, text=col)
            if col == "№":
                tree_achievements.column(col, width=50)
            else:
                tree_achievements.column(col, width=200)
        
        for achievement in achievements:
            ach_index, title, created_date = achievement
            tree_achievements.insert("", tk.END, values=(ach_index + 1, title, created_date))
        
        scrollbar_achievements = ttk.Scrollbar(achievements_frame, orient=tk.VERTICAL, command=tree_achievements.yview)
        tree_achievements.configure(yscrollcommand=scrollbar_achievements.set)
        
        tree_achievements.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        scrollbar_achievements.pack(side=tk.RIGHT, fill=tk.Y, pady=5)
        
        achievements_buttons_frame = ttk.Frame(achievements_frame)
        achievements_buttons_frame.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Button(achievements_buttons_frame, text="Добавить достижение", 
                  command=lambda: self.add_achievement_dialog(student_id, dialog)).pack(side=tk.LEFT, padx=5)
        ttk.Button(achievements_buttons_frame, text="Удалить достижение", 
                  command=lambda: self.delete_selected_achievement(tree_achievements, student_id, dialog)).pack(side=tk.LEFT, padx=5)
        
        button_frame = ttk.Frame(dialog)
        button_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Button(button_frame, text="Закрыть", command=dialog.destroy).pack(side=tk.RIGHT, padx=5)
        
        self.current_student_dialog = dialog
        self.current_student_id = student_id
        self.current_achievements_tree = tree_achievements
    
    def add_achievement_dialog(self, student_id: int, parent_dialog) -> None:
        """Диалог добавления достижения."""
        dialog = tk.Toplevel(parent_dialog)
        dialog.title("Добавить достижение")
        dialog.geometry("400x150")
        dialog.transient(parent_dialog)
        dialog.grab_set()
        
        ttk.Label(dialog, text="Название достижения:").pack(pady=(20, 0))
        title_entry = ttk.Entry(dialog, width=40)
        title_entry.pack(pady=10)
        
        def save_achievement() -> None:
            title = title_entry.get().strip()
            if not title:
                self.show_status("Ошибка: Введите название достижения")
                return
            
            success, message = self.db.add_achievement(student_id, title)
            
            if success:
                self.show_status(message)
                self.load_data() 
                
                if hasattr(self, 'current_achievements_tree') and self.current_student_id == student_id:
                    for item in self.current_achievements_tree.get_children():
                        self.current_achievements_tree.delete(item)
                    
                    achievements = self.db.get_student_achievements(student_id)
                    for achievement in achievements:
                        ach_index, title, created_date = achievement
                        self.current_achievements_tree.insert("", tk.END, values=(ach_index + 1, title, created_date))
                
                dialog.destroy()
            else:
                self.show_status(message)
        
        ttk.Button(dialog, text="Сохранить", command=save_achievement).pack(pady=10)
    
    def delete_selected_achievement(self, tree_achievements, student_id: int, parent_dialog) -> None:
        """Удаление выбранного достижения."""
        selection = tree_achievements.selection()
        if not selection:
            self.show_status("Внимание: Выберите достижение для удаления")
            return
        
        selected_item = tree_achievements.item(selection[0])
        achievement_index = int(selected_item['values'][0]) - 1
        achievement_title = selected_item['values'][1]
        
        if messagebox.askyesno("Подтверждение удаления", 
                              f"Вы уверены, что хотите удалить достижение '{achievement_title}'?"):
            success, message = self.db.delete_achievement(student_id, achievement_index)
            self.show_status(message)
            
            if success:
                tree_achievements.delete(selection[0])
                self.load_data() 

                for i, item in enumerate(tree_achievements.get_children()):
                    values = list(tree_achievements.item(item)['values'])
                    values[0] = i + 1
                    tree_achievements.item(item, values=values) 
    
    def on_student_double_click(self, event) -> None:
        """Обработчик двойного клика по студенту."""
        item_id = self.tree.identify_row(event.y)
        if item_id:
            self.tree.selection_set(item_id)
            self.show_student_details()
    
    def run(self) -> None:
        """Запуск главного цикла приложения."""
        self.root.mainloop()
        self.db.close()


def main() -> None:
    """Точка входа в приложение."""
    app = TrackerApp()
    app.run()


if __name__ == "__main__":
    main()