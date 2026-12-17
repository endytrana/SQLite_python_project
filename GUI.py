import re
import statistics
import tkinter as tk
from tkinter import messagebox, ttk
import Class_hocsinh
import DB_function
SUBJECTS = ["Toan", "Van", "Ly", "Hoa", "Anh", "Su", "CongNghe"]
SUBJECT_LABELS = {"Toan": "Toan","Van": "Van","Ly": "Ly","Hoa": "Hoa","Anh": "Anh","Su": "Su","CongNghe": "Cong nghe","TrungBinh": "Trung binh",}
ALL_COLUMNS = ["ID", "Lop", "HoTen", *SUBJECTS, "TrungBinh"]
COLUMN_LABELS = {"ID": "ID","Lop": "Lop","HoTen": "Ho ten",**SUBJECT_LABELS,"TrungBinh": "Trung binh",}
LABELS_TO_COLUMNS = {v: k for k, v in COLUMN_LABELS.items()}
class StudentGradeApp:
	def __init__(self, root):
		DB_function.Ensure_connection()
		self.root = root
		self.root.title("Quan ly diem hoc sinh")
		self.root.geometry("1120x700")
		self.root.minsize(850, 540)
		self.active_class = tk.StringVar()
		self.sort_column = tk.StringVar(value="ID")
		self.sort_reverse = tk.BooleanVar(value=False)
		self.previous_sort_column = None
		self.tree_columns = ALL_COLUMNS
		self._build_layout()
		self.refresh_classes()
		self.update_class_size_label()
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
		ttk.Label(header, text="Lop hien tai:").pack(side="left", padx=(0, 6))
		self.table_combo = ttk.Combobox(header, textvariable=self.active_class, state="readonly", width=28)
		self.table_combo.pack(side="left", padx=(0, 8))
		self.table_combo.bind("<<ComboboxSelected>>", lambda _event: self.switch_class())
		ttk.Button(header, text="Tai lai", command=self.refresh_classes).pack(side="left", padx=3)
		ttk.Button(header, text="Tao lop moi", command=self.add_class_dialog).pack(side="left", padx=3)
		ttk.Button(header, text="Xoa lop", command=self.delete_class).pack(side="left", padx=3)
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
		ttk.Button(toolbar, text="Them hoc sinh", command=lambda: self._student_form("Them hoc sinh")).pack(side="left", padx=(0, 5))
		ttk.Button(toolbar, text="Cap nhat", command=self.edit_student_dialog).pack(side="left", padx=5)
		ttk.Button(toolbar, text="Xoa hoc sinh", command=self.delete_student).pack(side="left", padx=5)
		ttk.Button(toolbar, text="Tai lai", command=self.show_all_records).pack(side="left", padx=5)
		ttk.Label(toolbar, text="Sap xep:").pack(side="left", padx=(20, 6))
		self.sort_combo = ttk.Combobox(toolbar,textvariable=self.sort_column,state="readonly",width=18,values=[COLUMN_LABELS[column] for column in ALL_COLUMNS],)
		self.sort_combo.current(0)
		self.sort_combo.pack(side="left")
		self.sort_combo.bind("<<ComboboxSelected>>", lambda _event: self.sort_records(self.sort_column.get()))
		self.class_size_label = ttk.Label(toolbar, text="")
		self.class_size_label.pack(side="right")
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
		self.subject_sort_combo = ttk.Combobox(controls,textvariable=self.subject_sort,state="readonly",width=18,values=["ID", "Lop", "Ho Ten", "Mon 1", "Mon 2", "Mon 3", "Trung binh 3 mon"],)
		self.subject_sort_combo.pack(side="left", padx=(0, 8))
		ttk.Button(controls, text="Xem ket qua", command=self.show_three_subjects).pack(side="left")
		self.subjects_tree = ttk.Treeview(self.subjects_tab, show="headings", selectmode="browse")
		self.subjects_tree.pack(fill="both", expand=True)
	def _build_statistics_tab(self):
		controls = ttk.Frame(self.statistics_tab)
		controls.pack(fill="x", pady=(0, 12))
		ttk.Label(controls, text="Mon hoc:").pack(side="left", padx=(0, 6))
		self.statistics_subject = tk.StringVar(value=SUBJECTS[0])
		ttk.Combobox(controls,textvariable=self.statistics_subject,state="readonly",width=18,values=(SUBJECTS+["TrungBinh"]),).pack(side="left", padx=(0, 8))
		ttk.Button(controls, text="Tinh thong ke", command=self.show_statistics).pack(side="left")
		self.statistics_result = ttk.Label(self.statistics_tab,text="Chon bang va mon hoc de xem thong ke.",justify="left",font=("TkDefaultFont", 11),)
		self.statistics_result.pack(anchor="w", pady=8)
	def refresh_classes(self):
		Class = DB_function.Get_class_list()
		Class.insert(0,"Tat ca")
		previous = self.active_class.get()
		self.table_combo["values"] = Class
		if previous not in Class:
			self.active_class.set(Class[0])
		self.show_all_records()
	def add_class_dialog(self):
		dialog = tk.Toplevel(self.root)
		dialog.title("Them lop moi")
		dialog.transient(self.root)
		dialog.resizable(False, False)
		body = ttk.Frame(dialog, padding=16)
		body.pack(fill="both", expand=True)
		ttk.Label(body, text="Ten lop:").grid(row=0, column=0, sticky="w")
		name_var = tk.StringVar()
		entry = ttk.Entry(body, textvariable=name_var, width=34)
		entry.grid(row=1, column=0, pady=(6, 12), sticky="ew")
		def add():
			name = name_var.get().strip()
			if name in DB_function.Get_class_list():
				messagebox.showwarning("Lop da ton tai", f"Lop '{name}' da ton tai.", parent=dialog)
				return
			if name in ["","Tat ca"]:
				messagebox.showwarning("Ten lop khong hop le", f"Ten lop '{name}' khong hop le.", parent=dialog)
				return
			DB_function.Create_class(name)
			self.active_class.set(name)
			self.refresh_classes()
			dialog.destroy()
		buttons = ttk.Frame(body)
		buttons.grid(row=2, column=0, sticky="e")
		ttk.Button(buttons, text="Huy", command=dialog.destroy).pack(side="right", padx=(6, 0))
		ttk.Button(buttons, text="Them", command=add).pack(side="right")
		entry.focus_set()
		dialog.bind("<Return>", lambda _event: add())
	def delete_class(self):
		class_name = self.active_class.get()
		if class_name=="Tat ca":
			if messagebox.askyesno("Xac nhan xoa", "Xoa toan bo du lieu trong tat ca cac lop?", parent=self.root):
				DB_function.Delete_all_data()
		elif messagebox.askyesno("Xac nhan xoa", f"Xoa lop '{class_name}' va toan bo du lieu trong lop?", parent=self.root):
			DB_function.Delete_class(class_name)
		self.refresh_classes()
	def _configure_tree(self, columns):
		self.tree_columns = list(columns)
		self.tree.configure(columns=self.tree_columns)
		for column in self.tree_columns:
			self.tree.heading(column, text=COLUMN_LABELS.get(column, column), command=lambda c=column: self.sort_records(c))
			width = 90 if column in SUBJECTS or column == "TrungBinh" else 105
			self.tree.column(column, width=width, minwidth=70, anchor="center", stretch=True)
	@staticmethod
	def _format_value(value):
		if isinstance(value, float):
			return f"{value:.2f}"
		return value
	def show_all_records(self):
		if not hasattr(self, "tree"):
			return
		class_name = self.active_class.get()
		self._configure_tree(ALL_COLUMNS)
		rows = DB_function.Get_table_data(None if class_name == "Tat ca" else class_name, LABELS_TO_COLUMNS.get(self.sort_column.get()))
		if self.sort_reverse.get():
			rows.reverse()
		self.tree.delete(*self.tree.get_children())
		for row in rows:
			self.tree.insert("", "end", values=[self._format_value(value) for value in row])
		self.update_class_size_label()
	def switch_class(self):
		self.sort_reverse.set(False)
		self.update_class_size_label()
		self.show_all_records()
	def sort_records(self, column,_event=None):
		if self.previous_sort_column == column:
			self.sort_reverse.set(not self.sort_reverse.get())
		else:
			self.sort_reverse.set(False)
			self.previous_sort_column = column
		self.sort_column.set(COLUMN_LABELS.get(column, column))
		self.show_all_records()
	def _student_form(self, title, initial=None, update=False):
		dialog = tk.Toplevel(self.root)
		dialog.title(title)
		dialog.transient(self.root)
		dialog.resizable(False, False)
		body = ttk.Frame(dialog, padding=16)
		body.pack(fill="both", expand=True)
		variables = {}
		for index, field in enumerate(ALL_COLUMNS[:-1]):
			label = COLUMN_LABELS.get(field, field)
			ttk.Label(body, text=label + ":").grid(row=index, column=0, sticky="w", padx=(0, 12), pady=4)
			value = "" if initial is None else str(initial.get(field, ""))
			variable = tk.StringVar(value=value)
			variables[field] = variable
			entry = ttk.Entry(body, textvariable=variable, width=28)
			entry.grid(row=index, column=1, pady=4, sticky="ew")
			if update and field in ("ID", "Lop", "HoTen"):
				entry.state(["readonly"])
		def save():
				student_id = variables["ID"].get().strip()
				if not re.match(r"^\d+$", student_id):
					messagebox.showwarning("ID khong hop le", "ID phai la so nguyen duong.", parent=dialog)
					return
				student_id = int(student_id)
				Personal_infos={"ID": student_id}
				grades = {}
				for subject in SUBJECTS:
					grade = variables[subject].get().strip()
					if not re.match(r"^\d+(\.\d+)?$", grade):
						messagebox.showwarning("Diem khong hop le", f"Diem {subject} phai la so.", parent=dialog)
						return
					grade = float(grade)
					if grade <0:
						messagebox.showwarning("Diem khong hop le", f"Diem {subject} phai lon hon hoac bang 0.", parent=dialog)
						return
					if grade >10:
						messagebox.showwarning("Diem khong hop le", f"Diem {subject} phai nho hon hoac bang 10.", parent=dialog)
						return
					grades[subject] = grade
				for info in ALL_COLUMNS[1:3]:
					Personal_info=variables[info].get().strip()
					if not Personal_info:
						messagebox.showwarning("Thong tin khong hop le", f"{info} khong duoc de trong.", parent=dialog)
						return
					Personal_infos[info] = Personal_info
				if Personal_infos["Lop"]=="Tat ca":
					messagebox.showwarning("Ten lop khong hop le", f"Ten lop '{Personal_infos["Lop"]}' khong hop le.", parent=dialog)
					return
				if update:
					DB_function.Update_data(student_id, **grades)
				else:
					if Personal_infos["ID"] in DB_function.Get_ID_list():
						messagebox.showwarning("ID da ton tai", f"ID {Personal_infos['ID']} da ton tai trong co so du lieu.", parent=dialog)
						return
					student = Class_hocsinh.HocSinh(*[Personal_infos[info] for info in ALL_COLUMNS[:3]], *[grades[subject] for subject in SUBJECTS])
					DB_function.Insert_data(student)
				dialog.destroy()
				self.show_all_records()
		button_row = ttk.Frame(body)
		button_row.grid(row=len(ALL_COLUMNS[:-1]), column=0, columnspan=2, sticky="e", pady=(12, 0))
		ttk.Button(button_row, text="Huy", command=dialog.destroy).pack(side="right", padx=(6, 0))
		ttk.Button(button_row, text="Luu", command=save).pack(side="right")
		dialog.bind("<Return>", lambda _event: save())
	def update_class_size_label(self):
		class_name = self.active_class.get()
		size = DB_function.Get_class_size(None if class_name == "Tat ca" else class_name)
		self.class_size_label.configure(text=f"So hoc sinh: {size}")
	def edit_student_dialog(self):
		selected = self.tree.selection()
		if not selected:
			messagebox.showinfo("Chua chon hoc sinh", "Hay chon mot hoc sinh de cap nhat.", parent=self.root)
			return
		values = self.tree.item(selected[0], "values")
		initial = dict(zip(ALL_COLUMNS, values))
		self._student_form("Cap nhat diem", initial=initial, update=True)
	def delete_student(self):
		class_name = self.active_class.get()
		selected = self.tree.selection()
		if not selected:
			messagebox.showinfo("Chua chon hoc sinh", "Hay chon mot hoc sinh de xoa.", parent=self.root)
			return
		values = self.tree.item(selected[0], "values")
		if not messagebox.askyesno("Xac nhan xoa", f"Xoa hoc sinh ID {values[0]}?", parent=self.root):
			return
		student_id = int(values[0])
		DB_function.Delete_data(student_id)
		self.show_all_records()
	def show_three_subjects(self):
		class_name = self.active_class.get()
		subjects = [value.get() for value in self.subject_vars]
		if len(set(subjects)) != 3:
			messagebox.showwarning("Mon hoc trung nhau", "Hay chon ba mon hoc khac nhau.", parent=self.root)
			return
		sort_choice = self.subject_sort.get()
		sort_by = {"ID": "ID","Lop": "Lop","Ho Ten": "HoTen","Mon 1": subjects[0],"Mon 2": subjects[1],"Mon 3": subjects[2],"Trung binh 3 mon": "TrungBinh",}[sort_choice]
		rows = DB_function.Get_3_subjects(*subjects,None if class_name=="Tat ca" else class_name, sort_by=sort_by)
		columns = ["ID", "Lop", "HoTen", *subjects, "TrungBinh"]
		self._populate_tree(self.subjects_tree, columns, rows)
	def _populate_tree(self, tree, columns, rows):
		tree.delete(*tree.get_children())
		tree.configure(columns=columns)
		for column in columns:
			tree.heading(column, text=COLUMN_LABELS.get(column, column))
			tree.column(column, width=105, minwidth=70, anchor="center", stretch=True)
		for row in rows:
			values = [self._format_value(value) for value in row]
			tree.insert("", "end", values=values)
	def show_statistics(self):
		class_name = self.active_class.get()
		class_name= None if class_name == "Tat ca" else class_name
		subject = self.statistics_subject.get()
		average = DB_function.Get_average(class_name, subject)
		high_median = DB_function.Get_high_median(class_name, subject)
		low_median = DB_function.Get_low_median(class_name, subject)
		upper_outlier,lower_outlier=DB_function.Get_outlier(class_name, subject)
		variance = DB_function.Get_variance(class_name, subject) if DB_function.Get_class_size(class_name) > 1 else None
		variance_text = self._format_value(variance) if variance is not None else "Khong du mau (can it nhat 2 hoc sinh)"
		if variance is not None:
			variance_rating = "Co su phan phoi" if variance > 4 else "Hoc sinh hoc deu"
		else:
			variance_rating=""
		self.statistics_result.configure(text=(f"Mon: {SUBJECT_LABELS[subject]}\nSo hoc sinh: {DB_function.Get_class_size(class_name)}\nTrung binh: {average:.2f}\nTu phan vi thu 3: {high_median:.2f}\nSo hoc sinh vuot bac: {len(upper_outlier)}\nTu phan vi thu 1: {low_median:.2f}\nSo hoc sinh qua thap: {len(lower_outlier)}\nPhuong sai mau: {variance_text}\n{variance_rating}"))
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