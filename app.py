import csv
import re
import tkinter as tk
from tkinter import filedialog, messagebox, ttk


COURSES = (
    "Основы Python",
    "Разработка приложений в Tkinter",
    "Веб-разработка",
    "Работа с базами данных",
    "Компьютерная графика",
)

STUDY_FORMATS = ("Очное обучение", "Дистанционное обучение", "Смешанный формат")

EXTRA_OPTIONS = (
    "Получение сертификата",
    "Доступ к видеозаписям",
    "Дополнительные практические занятия",
)

CSV_FIELDS = (
    "Ф. И. О.",
    "Возраст",
    "Телефон",
    "Электронная почта",
    "Курс",
    "Форма обучения",
    "Дополнительные возможности",
)


class CourseRegistrationApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Регистрация на учебные курсы")
        self.root.geometry("900x700")
        self.root.minsize(650, 500)
        self.root.configure(bg="#f4f7fb")

        self.students = {}
        self.entries = {}
        self.course_var = tk.StringVar()
        self.format_var = tk.StringVar()
        self.extra_vars = {option: tk.BooleanVar() for option in EXTRA_OPTIONS}
        self.search_var = tk.StringVar()

        self._configure_styles()
        self._build_interface()
        self.search_var.trace_add("write", self._filter_students)

    def _configure_styles(self):
        style = ttk.Style()
        style.configure("Treeview", rowheight=25, font=("Segoe UI", 9))
        style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"))
        style.configure("TCombobox", padding=4)

    def _build_interface(self):
        main = ttk.Frame(self.root, padding=12)
        main.pack(fill=tk.BOTH, expand=True)

        form_area = ttk.Frame(main)
        form_area.pack(fill=tk.X)

        student_frame = ttk.LabelFrame(form_area, text="Данные студента", padding=10)
        student_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 6))
        self._build_student_fields(student_frame)

        choices_frame = ttk.Frame(form_area)
        choices_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(6, 0))
        self._build_course_options(choices_frame)
        self._build_training_options(choices_frame)
        self._build_extras(choices_frame)

        self._build_form_buttons(main)
        self._build_student_list(main)

    def _build_student_fields(self, parent):
        labels = (
            ("Фамилия", "surname"),
            ("Имя", "first_name"),
            ("Отчество", "patronymic"),
            ("Возраст", "age"),
            ("Номер телефона", "phone"),
            ("Электронная почта", "email"),
            ("Учебное заведение", "institution"),
        )
        for row, (label, key) in enumerate(labels):
            ttk.Label(parent, text=label).grid(row=row, column=0, sticky=tk.W, pady=4)
            entry = ttk.Entry(parent)
            entry.grid(row=row, column=1, sticky=tk.EW, padx=(8, 0), pady=4)
            self.entries[key] = entry
        parent.columnconfigure(1, weight=1)

    def _build_course_options(self, parent):
        frame = ttk.LabelFrame(parent, text="Учебный курс", padding=10)
        frame.pack(fill=tk.X, pady=(0, 8))
        ttk.Label(frame, text="Выберите курс:").pack(anchor=tk.W)
        course_box = ttk.Combobox(
            frame,
            textvariable=self.course_var,
            values=COURSES,
            state="readonly",
        )
        course_box.pack(fill=tk.X, pady=(5, 0))

    def _build_training_options(self, parent):
        frame = ttk.LabelFrame(parent, text="Форма обучения", padding=10)
        frame.pack(fill=tk.X, pady=8)
        for option in STUDY_FORMATS:
            ttk.Radiobutton(
                frame,
                text=option,
                value=option,
                variable=self.format_var,
            ).pack(anchor=tk.W, pady=2)

    def _build_extras(self, parent):
        frame = ttk.LabelFrame(parent, text="Дополнительные возможности", padding=10)
        frame.pack(fill=tk.X, pady=8)
        for option, variable in self.extra_vars.items():
            ttk.Checkbutton(frame, text=option, variable=variable).pack(
                anchor=tk.W, pady=2
            )

    def _build_form_buttons(self, parent):
        frame = ttk.Frame(parent)
        frame.pack(fill=tk.X, pady=10)
        buttons = (
            ("Зарегистрироваться", self.register_student),
            ("Очистить форму", self.clear_form),
            ("Удалить выбранную запись", self.delete_student),
            ("Показать подробности", self.show_details),
            ("Сохранить в файл", self.save_students),
            ("Закрыть программу", self.root.destroy),
        )
        for index, (text, command) in enumerate(buttons):
            button = ttk.Button(frame, text=text, command=command)
            button.grid(row=index // 3, column=index % 3, sticky=tk.EW, padx=3, pady=2)
        for column in range(3):
            frame.columnconfigure(column, weight=1)

    def _build_student_list(self, parent):
        frame = ttk.LabelFrame(parent, text="Зарегистрированные студенты", padding=8)
        frame.pack(fill=tk.BOTH, expand=True)

        search_frame = ttk.Frame(frame)
        search_frame.pack(fill=tk.X, pady=(0, 8))
        ttk.Label(search_frame, text="Поиск по Ф. И. О. или курсу:").pack(
            side=tk.LEFT
        )
        ttk.Entry(search_frame, textvariable=self.search_var).pack(
            side=tk.LEFT, fill=tk.X, expand=True, padx=(8, 0)
        )

        columns = ("name", "age", "course", "format", "phone")
        self.tree = ttk.Treeview(frame, columns=columns, show="headings")
        headings = (
            ("name", "Ф. И. О.", 190),
            ("age", "Возраст", 65),
            ("course", "Курс", 190),
            ("format", "Форма обучения", 145),
            ("phone", "Телефон", 125),
        )
        for column, title, width in headings:
            self.tree.heading(column, text=title)
            self.tree.column(column, width=width, minwidth=55)

        scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def _read_and_validate_form(self):
        data = {key: entry.get().strip() for key, entry in self.entries.items()}
        required_fields = (
            ("surname", "фамилию"),
            ("first_name", "имя"),
            ("patronymic", "отчество"),
            ("age", "возраст"),
            ("phone", "номер телефона"),
            ("email", "электронную почту"),
            ("institution", "учебное заведение"),
        )
        for key, label in required_fields:
            if not data[key]:
                raise ValueError(f"Заполните поле «{label}».")

        try:
            age = int(data["age"])
        except ValueError:
            raise ValueError("Возраст должен быть целым числом.") from None
        if not 14 <= age <= 80:
            raise ValueError("Возраст должен быть от 14 до 80 лет.")

        if "@" not in data["email"] or "." not in data["email"]:
            raise ValueError("Электронная почта должна содержать символы @ и .")
        if not re.fullmatch(r"\+?\d+", data["phone"]):
            raise ValueError("Телефон может содержать только цифры и + в начале.")
        if not self.course_var.get():
            raise ValueError("Выберите учебный курс.")
        if not self.format_var.get():
            raise ValueError("Выберите форму обучения.")

        data["age"] = age
        data["course"] = self.course_var.get()
        data["study_format"] = self.format_var.get()
        data["extras"] = [
            option for option, variable in self.extra_vars.items() if variable.get()
        ]
        data["full_name"] = " ".join(
            (data["surname"], data["first_name"], data["patronymic"])
        )
        return data

    def register_student(self):
        try:
            student = self._read_and_validate_form()
        except ValueError as error:
            messagebox.showerror("Ошибка регистрации", str(error), parent=self.root)
            return

        student_id = str(len(self.students) + 1)
        while student_id in self.students:
            student_id = str(int(student_id) + 1)
        self.students[student_id] = student
        self._filter_students()
        messagebox.showinfo(
            "Регистрация завершена",
            f"Студент {student['full_name']} успешно зарегистрирован.\n"
            f"Курс: {student['course']}\n"
            f"Форма обучения: {student['study_format']}",
            parent=self.root,
        )
        self.clear_form()

    def _filter_students(self, *_):
        query = self.search_var.get().strip().casefold()
        for item in self.tree.get_children():
            self.tree.delete(item)
        for student_id, student in self.students.items():
            searchable = f"{student['full_name']} {student['course']}".casefold()
            if not query or query in searchable:
                self.tree.insert(
                    "",
                    tk.END,
                    iid=student_id,
                    values=(
                        student["full_name"],
                        student["age"],
                        student["course"],
                        student["study_format"],
                        student["phone"],
                    ),
                )

    def clear_form(self):
        for entry in self.entries.values():
            entry.delete(0, tk.END)
        self.course_var.set("")
        self.format_var.set("")
        for variable in self.extra_vars.values():
            variable.set(False)

    def delete_student(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showerror(
                "Удаление записи",
                "Сначала выберите запись в таблице.",
                parent=self.root,
            )
            return
        if messagebox.askyesno(
            "Подтверждение удаления",
            "Удалить выбранную запись?",
            parent=self.root,
        ):
            for student_id in selected:
                self.students.pop(student_id, None)
            self._filter_students()

    def show_details(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showerror(
                "Подробности",
                "Сначала выберите запись в таблице.",
                parent=self.root,
            )
            return
        student = self.students[selected[0]]
        details = (
            f"Ф. И. О.: {student['full_name']}\n"
            f"Возраст: {student['age']}\n"
            f"Телефон: {student['phone']}\n"
            f"Электронная почта: {student['email']}\n"
            f"Учебное заведение: {student['institution']}\n"
            f"Курс: {student['course']}\n"
            f"Форма обучения: {student['study_format']}\n"
            f"Дополнительные возможности: "
            f"{', '.join(student['extras']) or 'не выбраны'}"
        )
        messagebox.showinfo("Подробности студента", details, parent=self.root)

    def save_students(self):
        if not self.students:
            messagebox.showerror(
                "Сохранение",
                "Нет зарегистрированных студентов для сохранения.",
                parent=self.root,
            )
            return
        path = filedialog.asksaveasfilename(
            parent=self.root,
            title="Сохранить список студентов",
            defaultextension=".csv",
            filetypes=(("CSV-файл", "*.csv"), ("Все файлы", "*.*")),
            initialfile="students.csv",
        )
        if not path:
            return

        try:
            with open(path, "w", newline="", encoding="utf-8-sig") as file:
                writer = csv.DictWriter(file, fieldnames=CSV_FIELDS)
                writer.writeheader()
                for student in self.students.values():
                    writer.writerow(
                        {
                            "Ф. И. О.": student["full_name"],
                            "Возраст": student["age"],
                            "Телефон": student["phone"],
                            "Электронная почта": student["email"],
                            "Курс": student["course"],
                            "Форма обучения": student["study_format"],
                            "Дополнительные возможности": ", ".join(
                                student["extras"]
                            ),
                        }
                    )
        except OSError as error:
            messagebox.showerror(
                "Ошибка сохранения",
                f"Не удалось сохранить файл:\n{error}",
                parent=self.root,
            )
            return
        messagebox.showinfo(
            "Сохранение завершено",
            f"Данные сохранены в файл:\n{path}",
            parent=self.root,
        )


def main():
    root = tk.Tk()
    CourseRegistrationApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
