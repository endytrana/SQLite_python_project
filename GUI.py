import re
import statistics
import tkinter as tk
from tkinter import messagebox, ttk

import Class_hocsinh
import DB_function


SUBJECTS = ["Toan", "Van", "Ly", "Hoa", "Anh", "Su", "CongNghe"]
SUBJECT_LABELS = {
	"Toan": "Toan",
	"Van": "Van",
	"Ly": "Ly",
	"Hoa": "Hoa",
	"Anh": "Anh",
	"Su": "Su",
	"CongNghe": "Cong nghe",
	"TrungBinh": "Trung binh",
}
ALL_COLUMNS = ["ID", "Ho", "Ten", *SUBJECTS, "TrungBinh"]
COLUMN_LABELS = {
	"ID": "ID",
	"Ho": "Ho",
	"Ten": "Ten",
	**SUBJECT_LABELS,
	"TrungBinh": "Trung binh",
}


class StudentGradeApp:
	def __init__(self, root):
		DB_function.Ensure_connection()
		self.root = root
		self.root.title("Quan ly diem hoc sinh")
		self.root.geometry("1120x700")
		self.root.minsize(850, 540)
		self.active_table = tk.StringVar()
		self.sort_column = "ID"
		self.sort_reverse = False
		self.tree_columns = ALL_COLUMNS

		self._build_layout()
		self.refresh_tables()
		self.root.protocol("WM_DELETE_WINDOW", self.close)

	def _build_layout(self):
		style = ttk.Style(self.root)
		if "clam" in style.theme_names():
			style.theme_use("clam")
		style.configure("Treeview", rowheight=27)
		style.configure("Treeview.Heading", font=("TkDefaultFont", 10, "bold"))

		header = ttk.Frame(self.root, padding=(14, 12))
		header.pack(fill="x")
		ttk.Label(header, text="Bang diem", font=("TkDefaultFont", 18, "bold")).pack(side="left", padx=(0, 16))
		ttk.Label(header, text="Bang du lieu:").pack(side="left", padx=(0, 6))
		self.table_combo = ttk.Combobox(
			header, textvariable=self.active_table, state="readonly", width=28
		)
		self.table_combo.pack(side="left", padx=(0, 8))
		self.table_combo.bind("<<ComboboxSelected>>", lambda _event: self.show_all_records())
		ttk.Button(header, text="Lam moi", command=self.refresh_tables).pack(side="left", padx=3)
		ttk.Button(header, text="Tao bang", command=self.create_table_dialog).pack(side="left", padx=3)
		ttk.Button(header, text="Xoa bang", command=self.delete_table).pack(side="left", padx=3)

		self.notebook = ttk.Notebook(self.root)
		self.notebook.pack(fill="both", expand=True, padx=14, pady=(0, 14))
		self.records_tab = ttk.Frame(self.notebook, padding=10)
		self.subjects_tab = ttk.Frame(self.notebook, padding=10)
		self.statistics_tab = ttk.Frame(self.notebook, padding=10)
		self.notebook.add(self.records_tab, text="Hoc sinh")
		self.notebook.add(self.subjects_tab, text="Diem 3 mon")
		self.notebook.add(self.statistics_tab, text="Thong ke mon hoc")

		self._build_records_tab()
		self._build_subjects_tab()
		self._build_statistics_tab()

	def _build_records_tab(self):
		toolbar = ttk.Frame(self.records_tab)
		toolbar.pack(fill="x", pady=(0, 10))
		ttk.Button(toolbar, text="Them hoc sinh", command=self.add_student_dialog).pack(side="left", padx=(0, 5))
		ttk.Button(toolbar, text="Cap nhat", command=self.edit_student_dialog).pack(side="left", padx=5)
		ttk.Button(toolbar, text="Xoa hoc sinh", command=self.delete_student).pack(side="left", padx=5)
		ttk.Button(toolbar, text="Tai lai", command=self.show_all_records).pack(side="left", padx=5)
		ttk.Label(toolbar, text="Sap xep:").pack(side="left", padx=(20, 6))
		self.sort_combo = ttk.Combobox(
			toolbar,
			state="readonly",
			width=18,
			values=[COLUMN_LABELS[column] for column in ALL_COLUMNS],
		)
		self.sort_combo.current(0)
		self.sort_combo.pack(side="left")
		self.sort_combo.bind("<<ComboboxSelected>>", self._sort_selected)

		grid_frame = ttk.Frame(self.records_tab)
		grid_frame.pack(fill="both", expand=True)
		self.tree = ttk.Treeview(grid_frame, show="headings", selectmode="browse")
		vertical = ttk.Scrollbar(grid_frame, orient="vertical", command=self.tree.yview)
		horizontal = ttk.Scrollbar(grid_frame, orient="horizontal", command=self.tree.xview)
		self.tree.configure(yscrollcommand=vertical.set, xscrollcommand=horizontal.set)
		self.tree.grid(row=0, column=0, sticky="nsew")
		vertical.grid(row=0, column=1, sticky="ns")
		horizontal.grid(row=1, column=0, sticky="ew")
		grid_frame.rowconfigure(0, weight=1)
		grid_frame.columnconfigure(0, weight=1)
		self.tree.bind("<Double-1>", lambda _event: self.edit_student_dialog())
		self._configure_tree(ALL_COLUMNS)

	def _build_subjects_tab(self):
		controls = ttk.Frame(self.subjects_tab)
		controls.pack(fill="x", pady=(0, 10))
		self.subject_vars = []
		for index in range(3):
			ttk.Label(controls, text=f"Mon {index + 1}:").pack(side="left", padx=(0, 5))
			subject = tk.StringVar(value=SUBJECTS[index])
			combo = ttk.Combobox(controls, textvariable=subject, state="readonly", width=14, values=SUBJECTS)
			combo.pack(side="left", padx=(0, 12))
			self.subject_vars.append(subject)
		ttk.Label(controls, text="Sap xep theo:").pack(side="left", padx=(0, 5))
		self.subject_sort = tk.StringVar(value="ID")
		self.subject_sort_combo = ttk.Combobox(
			controls,
			textvariable=self.subject_sort,
			state="readonly",
			width=18,
			values=["ID", "Ho", "Ten", "Mon 1", "Mon 2", "Mon 3", "Trung binh 3 mon"],
		)
		self.subject_sort_combo.pack(side="left", padx=(0, 8))
		ttk.Button(controls, text="Xem ket qua", command=self.show_three_subjects).pack(side="left")
		self.subjects_tree = ttk.Treeview(self.subjects_tab, show="headings", selectmode="browse")
		self.subjects_tree.pack(fill="both", expand=True)

	def _build_statistics_tab(self):
		controls = ttk.Frame(self.statistics_tab)
		controls.pack(fill="x", pady=(0, 12))
		ttk.Label(controls, text="Mon hoc:").pack(side="left", padx=(0, 6))
		self.statistics_subject = tk.StringVar(value=SUBJECTS[0])
		ttk.Combobox(
			controls,
			textvariable=self.statistics_subject,
			state="readonly",
			width=18,
			values=(SUBJECTS+["TrungBinh"]),
		).pack(side="left", padx=(0, 8))
		ttk.Button(controls, text="Tinh thong ke", command=self.show_statistics).pack(side="left")
		self.statistics_result = ttk.Label(
			self.statistics_tab,
			text="Chon bang va mon hoc de xem thong ke.",
			justify="left",
			font=("TkDefaultFont", 11),
		)
		self.statistics_result.pack(anchor="w", pady=8)

	def _require_table(self):
		table_name = self.active_table.get()
		if not table_name:
			messagebox.showinfo("Chua chon bang", "Hay tao hoac chon mot bang du lieu truoc.", parent=self.root)
			return None
		return table_name

	def _show_error(self, action, error):
		messagebox.showerror("Loi", f"Khong the {action}:\n{error}", parent=self.root)

	def refresh_tables(self):
		try:
			tables = DB_function.Get_table_list()
		except sqlite_error_types() as error:
			self._show_error("tai danh sach bang", error)
			return
		previous = self.active_table.get()
		self.table_combo["values"] = tables
		if previous in tables:
			self.active_table.set(previous)
		elif tables:
			self.active_table.set(tables[0])
		else:
			self.active_table.set("")
		self.show_all_records()

	def create_table_dialog(self):
		dialog = tk.Toplevel(self.root)
		dialog.title("Tao bang moi")
		dialog.transient(self.root)
		dialog.resizable(False, False)
		body = ttk.Frame(dialog, padding=16)
		body.pack(fill="both", expand=True)
		ttk.Label(body, text="Ten bang (chi dung chu, so, dau gach duoi):").grid(row=0, column=0, sticky="w")
		name_var = tk.StringVar()
		entry = ttk.Entry(body, textvariable=name_var, width=34)
		entry.grid(row=1, column=0, pady=(6, 12), sticky="ew")

		def create():
			name = name_var.get().strip()
			if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", name):
				messagebox.showwarning("Ten bang khong hop le", "Ten bang phai bat dau bang chu cai hoac _ va chi gom chu, so, _.", parent=dialog)
				return
			try:
				if name in DB_function.Get_table_list():
					messagebox.showwarning("Bang da ton tai", f"Bang '{name}' da ton tai.", parent=dialog)
					return
				DB_function.Create_table(name)
			except sqlite_error_types() as error:
				self._show_error("tao bang", error)
				return
			self.active_table.set(name)
			self.refresh_tables()
			dialog.destroy()

		buttons = ttk.Frame(body)
		buttons.grid(row=2, column=0, sticky="e")
		ttk.Button(buttons, text="Huy", command=dialog.destroy).pack(side="right", padx=(6, 0))
		ttk.Button(buttons, text="Tao", command=create).pack(side="right")
		entry.focus_set()
		dialog.bind("<Return>", lambda _event: create())

	def delete_table(self):
		table_name = self._require_table()
		if table_name is None:
			return
		if not messagebox.askyesno("Xac nhan xoa", f"Xoa bang '{table_name}' va toan bo du lieu trong bang?", parent=self.root):
			return
		try:
			DB_function.Delete_table(table_name)
		except sqlite_error_types() as error:
			self._show_error("xoa bang", error)
			return
		self.active_table.set("")
		self.refresh_tables()

	def _configure_tree(self, columns):
		self.tree_columns = list(columns)
		self.tree.configure(columns=self.tree_columns)
		for column in self.tree_columns:
			self.tree.heading(column, text=COLUMN_LABELS.get(column, column), command=lambda col=column: self.sort_records(col))
			width = 90 if column in SUBJECTS or column == "TrungBinh" else 105
			self.tree.column(column, width=width, minwidth=70, anchor="center", stretch=True)

	def _populate_tree(self, tree, columns, rows):
		tree.delete(*tree.get_children())
		tree.configure(columns=columns)
		for column in columns:
			tree.heading(column, text=COLUMN_LABELS.get(column, column))
			tree.column(column, width=105, minwidth=70, anchor="center", stretch=True)
		for row in rows:
			values = [self._format_value(value) for value in row]
			tree.insert("", "end", values=values)

	@staticmethod
	def _format_value(value):
		if isinstance(value, float):
			return f"{value:.2f}"
		return value

	def show_all_records(self):
		if not hasattr(self, "tree"):
			return
		table_name = self.active_table.get()
		self._configure_tree(ALL_COLUMNS)
		if not table_name:
			self.tree.delete(*self.tree.get_children())
			return
		try:
			rows = DB_function.Get_table_data(table_name, self.sort_column)
		except sqlite_error_types() as error:
			self._show_error("doc du lieu", error)
			return
		self.tree.delete(*self.tree.get_children())
		for row in rows:
			self.tree.insert("", "end", values=[self._format_value(value) for value in row])

	def _sort_selected(self, _event=None):
		selected_label = self.sort_combo.get()
		self.sort_column = next(column for column in ALL_COLUMNS if COLUMN_LABELS[column] == selected_label)
		self.sort_reverse = False
		self.show_all_records()

	def sort_records(self, column):
		if self.sort_column == column:
			self.sort_reverse = not self.sort_reverse
		else:
			self.sort_column = column
			self.sort_reverse = False
		table_name = self.active_table.get()
		if table_name is None or not table_name:
			return
		try:
			rows = DB_function.Get_table_data(table_name, column)
		except sqlite_error_types() as error:
			self._show_error("sap xep du lieu", error)
			return
		if self.sort_reverse:
			rows.reverse()
		self.tree.delete(*self.tree.get_children())
		for row in rows:
			self.tree.insert("", "end", values=[self._format_value(value) for value in row])

	def _student_form(self, title, initial=None, update=False):
		table_name = self._require_table()
		if table_name is None:
			return
		dialog = tk.Toplevel(self.root)
		dialog.title(title)
		dialog.transient(self.root)
		dialog.resizable(False, False)
		body = ttk.Frame(dialog, padding=16)
		body.pack(fill="both", expand=True)
		field_names = ["ID", "Ho", "Ten", *SUBJECTS]
		variables = {}
		for index, field in enumerate(field_names):
			label = "Cong nghe" if field == "CongNghe" else field
			if update and field in SUBJECTS:
				label += " (de trong neu giu nguyen)"
			ttk.Label(body, text=label + ":").grid(row=index, column=0, sticky="w", padx=(0, 12), pady=4)
			value = "" if initial is None else str(initial.get(field, ""))
			variable = tk.StringVar(value=value)
			variables[field] = variable
			entry = ttk.Entry(body, textvariable=variable, width=28)
			entry.grid(row=index, column=1, pady=4, sticky="ew")
			if update and field in ("ID", "Ho", "Ten"):
				entry.state(["readonly"])

		def save():
			try:
				if update:
					student_id = int(variables["ID"].get().strip())
					if student_id not in DB_function.Get_ID_list(table_name):
						raise ValueError("ID khong ton tai.")
					grades = {}
					for subject in SUBJECTS:
						raw = variables[subject].get().strip()
						if raw:
							grade = float(raw)
							if grade == -1:
								raise ValueError("Diem -1 duoc dung lam gia tri bo qua; hay nhap diem khac.")
							grades[subject] = grade
					if not grades:
						raise ValueError("Hay nhap it nhat mot diem can cap nhat.")
					DB_function.Update_data(table_name, student_id, **grades)
				else:
					student_id = int(variables["ID"].get().strip())
					if student_id in DB_function.Get_ID_list(table_name):
						raise ValueError("ID da ton tai.")
					surname = variables["Ho"].get().strip()
					given_name = variables["Ten"].get().strip()
					if not surname or not given_name:
						raise ValueError("Ho va ten khong duoc de trong.")
					grades = [float(variables[subject].get().strip()) for subject in SUBJECTS]
					student = Class_hocsinh.HocSinh(student_id, surname, given_name, *grades)
					DB_function.Insert_data(table_name, student)
			except ValueError as error:
				messagebox.showwarning("Du lieu khong hop le", str(error), parent=dialog)
				return
			except sqlite_error_types() as error:
				self._show_error("luu du lieu", error)
				return
			dialog.destroy()
			self.show_all_records()

		button_row = ttk.Frame(body)
		button_row.grid(row=len(field_names), column=0, columnspan=2, sticky="e", pady=(12, 0))
		ttk.Button(button_row, text="Huy", command=dialog.destroy).pack(side="right", padx=(6, 0))
		ttk.Button(button_row, text="Luu", command=save).pack(side="right")
		dialog.bind("<Return>", lambda _event: save())

	def add_student_dialog(self):
		self._student_form("Them hoc sinh")

	def edit_student_dialog(self):
		table_name = self._require_table()
		if table_name is None:
			return
		selected = self.tree.selection()
		if not selected:
			messagebox.showinfo("Chua chon hoc sinh", "Hay chon mot dong de cap nhat.", parent=self.root)
			return
		values = self.tree.item(selected[0], "values")
		initial = dict(zip(ALL_COLUMNS, values))
		self._student_form("Cap nhat diem", initial=initial, update=True)

	def delete_student(self):
		table_name = self._require_table()
		if table_name is None:
			return
		selected = self.tree.selection()
		if not selected:
			messagebox.showinfo("Chua chon hoc sinh", "Hay chon mot dong de xoa.", parent=self.root)
			return
		values = self.tree.item(selected[0], "values")
		if not messagebox.askyesno("Xac nhan xoa", f"Xoa hoc sinh ID {values[0]}?", parent=self.root):
			return
		try:
			student_id = int(values[0])
			if student_id not in DB_function.Get_ID_list(table_name):
				messagebox.showwarning("ID khong ton tai", f"Khong tim thay hoc sinh ID {student_id}.", parent=self.root)
				return
			DB_function.Delete_data(table_name, student_id)
		except sqlite_error_types() as error:
			self._show_error("xoa hoc sinh", error)
			return
		self.show_all_records()

	def show_three_subjects(self):
		table_name = self._require_table()
		if table_name is None:
			return
		subjects = [value.get() for value in self.subject_vars]
		if len(set(subjects)) != 3:
			messagebox.showwarning("Mon hoc trung nhau", "Hay chon ba mon hoc khac nhau.", parent=self.root)
			return
		sort_choice = self.subject_sort.get()
		sort_by = {
			"ID": "ID",
			"Ho": "Ho",
			"Ten": "Ten",
			"Mon 1": subjects[0],
			"Mon 2": subjects[1],
			"Mon 3": subjects[2],
			"Trung binh 3 mon": "TrungBinh",
		}[sort_choice]
		try:
			rows = DB_function.Get_3_subjects(table_name, *subjects, sort_by=sort_by)
		except sqlite_error_types() as error:
			self._show_error("tao bang diem 3 mon", error)
			return
		if sort_by == "TrungBinh":
			rows.sort(key=lambda row: row[6])
		columns = ["ID", "Ho", "Ten", *subjects, "TrungBinh"]
		self._populate_tree(self.subjects_tree, columns, rows)

	def show_statistics(self):
		table_name = self._require_table()
		if table_name is None:
			return
		subject = self.statistics_subject.get()
		try:
			subject_index = ALL_COLUMNS.index(subject)
			grades = [row[subject_index] for row in DB_function.Get_table_data(table_name)]
			if not grades:
				self.statistics_result.configure(text="Khong co du lieu de tinh thong ke.")
				return
			average = DB_function.Get_average(table_name, subject)
			median = DB_function.Get_median(table_name, subject)
			high_median = DB_function.Get_high_median(table_name, subject)
			low_median = DB_function.Get_low_median(table_name, subject)
			variance = DB_function.Get_variance(table_name, subject) if len(grades) > 1 else None
		except (statistics.StatisticsError, ValueError, *sqlite_error_types()) as error:
			self._show_error("tinh thong ke", error)
			return
		variance_text = f"{variance:.2f}" if variance is not None else "Khong du mau (can it nhat 2 hoc sinh)"
		self.statistics_result.configure(
			text=(
				f"Mon: {SUBJECT_LABELS[subject]}\n"
				f"So hoc sinh: {len(grades)}\n"
				f"Trung binh: {average:.2f}\n"
				f"Trung vi: {median:.2f}\n"
				f"Trung vi cao: {high_median:.2f}\n"
				f"Trung vi thap: {low_median:.2f}\n"
				f"Phuong sai mau: {variance_text}"
			)
		)

	def close(self):
		self.root.destroy()


def sqlite_error_types():
	return (DB_function.sqlite3.Error,)


def main():
	root = tk.Tk()
	StudentGradeApp(root)
	root.mainloop()


if __name__ == "__main__":
	main()
