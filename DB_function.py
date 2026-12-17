import sqlite3
import Class_hocsinh
import statistics
import random
DATABASE_NAME = "bảng_điễ̉m.db"
conn=sqlite3.connect(DATABASE_NAME)
c=conn.cursor()
def Ensure_connection():
    global conn, c
    try:
        conn.execute("SELECT 1;")
    except sqlite3.ProgrammingError:
        conn=sqlite3.connect(DATABASE_NAME)
        c=conn.cursor()
    Create_student_table()
    Create_class_table()
def Create_student_table():
    with conn:
        c.execute("""CREATE TABLE IF NOT EXISTS Student (ID INTEGER PRIMARY KEY,Lop TEXT, HoTen TEXT, Toan REAL, Van REAL, Ly REAL, Hoa REAL, Anh REAL, Su REAL, CongNghe REAL, TrungBinh REAL);""")
def Create_class_table():
    with conn:
        c.execute("""CREATE TABLE IF NOT EXISTS Class (IDLop INTEGER PRIMARY KEY AUTOINCREMENT, Lop TEXT, SiSo INTEGER);""")
def Create_class(Class_name):
    if Class_name is None:
        raise ValueError("Class name cannot be None.")
    if Class_name in Get_class_list():
        raise ValueError("Class already exists in the database.")
    with conn:
        c.execute("""INSERT INTO Class (Lop, SiSo) VALUES (?, 0);""", (Class_name,))
def Insert_data(hoc_sinh):
    if hoc_sinh.lop is None:
        raise ValueError("Class name cannot be None.")
    if hoc_sinh.lop not in Get_class_list():
        Create_class(hoc_sinh.lop)
    if hoc_sinh.id in Get_ID_list():
        raise ValueError("ID already exists in the database.")
    Info=[hoc_sinh.id, hoc_sinh.lop, hoc_sinh.ho_ten, hoc_sinh.toan, hoc_sinh.van, hoc_sinh.ly, hoc_sinh.hoa, hoc_sinh.anh, hoc_sinh.su, hoc_sinh.cong_nghe]
    trung_binh=sum(Info[3:])/len(Info[3:])
    Info.append(trung_binh)
    with conn:
        c.execute("""INSERT INTO Student (ID, Lop, HoTen, Toan, Van, Ly, Hoa, Anh, Su, CongNghe, TrungBinh) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);""",
                  (Info[0], Info[1], Info[2], Info[3], Info[4], Info[5], Info[6], Info[7], Info[8], Info[9], Info[10]))
    Update_class_size(hoc_sinh.lop)
def Update_class_size(Class_name):
    with conn:
        c.execute("UPDATE Class SET SiSo = (SELECT COUNT(*) FROM Student WHERE Lop = ?) WHERE Lop = ?;", (Class_name, Class_name))
def Get_class_size(Class_name=None):
    if Class_name is None:
        c.execute("SELECT SUM(SiSo) FROM Class;")
        result = c.fetchone()
        return result[0]
    if Class_name not in Get_class_list():
        raise ValueError("Class does not exist in the database.")
    c.execute("SELECT SiSo FROM Class WHERE Lop = ?;", (Class_name,))
    result = c.fetchone()
    return result[0]
def Get_class_list():
    c.execute("SELECT Lop FROM Class;")
    return [class_name[0] for class_name in c.fetchall()]
def Get_table_data(Class=None, sort_by="ID"):
    if Class is None:
        c.execute("SELECT * FROM Student ORDER BY {};".format(sort_by))
    else:
        c.execute("SELECT * FROM Student WHERE Lop = ? ORDER BY {};".format(sort_by),(Class,))
    return c.fetchall()
def Get_ID_list():
    c.execute("SELECT ID FROM Student;")
    return [i[0] for i in c.fetchall()]
def Delete_class(class_name):
    with conn:
        c.execute("DELETE FROM Class WHERE Lop = ?;", (class_name,))
        c.execute("DELETE FROM Student WHERE Lop = ?;", (class_name,))
def Delete_all_data():
    with conn:
        c.execute("DELETE FROM Student;")
        c.execute("DELETE FROM Class;")
def Update_data(ID, Toan=-1, Van=-1, Ly=-1, Hoa=-1, Anh=-1, Su=-1, CongNghe=-1):
    if ID not in Get_ID_list():
        raise ValueError("ID does not exist in the database.")
    Dict={"Toan":Toan,"Van":Van,"Ly":Ly,"Hoa":Hoa,"Anh":Anh,"Su":Su,"CongNghe":CongNghe}
    with conn:
        for key, value in Dict.items():
            if value != -1:
                c.execute("UPDATE Student SET {} = ? WHERE ID = ?;".format(key), (value, ID))
        for i in Get_table_data():
            if i[0] == ID:
                trung_binh = round(sum(i[3:10]) / 7, 2)
                c.execute("UPDATE Student SET TrungBinh = ? WHERE ID = ?;".format("TrungBinh"), (trung_binh, ID))
def Delete_data(ID):
    c.execute("SELECT * FROM Student WHERE ID = ?;", (ID,))
    Class_name=c.fetchone()[1]
    with conn:
        c.execute("DELETE FROM Student WHERE ID = ?;", (ID,))
        if Class_name:
            Update_class_size(Class_name)
def Get_3_subjects(subject1, subject2, subject3,Class=None, sort_by="ID"):
    if sort_by=="TrungBinh":
        if Class is None:
            c.execute("SELECT {}, {}, {} FROM Student ORDER BY ID;".format(subject1, subject2, subject3))
        else:
            c.execute("SELECT {}, {}, {} FROM Student WHERE Lop = ? ORDER BY ID;".format(subject1, subject2, subject3), (Class,))
    else:
        if Class is None:
            c.execute("SELECT {}, {}, {} FROM Student ORDER BY {};".format(subject1, subject2, subject3, sort_by))
        else:
            c.execute("SELECT {}, {}, {} FROM Student WHERE Lop = ? ORDER BY {};".format(subject1, subject2, subject3, sort_by), (Class,))
    Grade=c.fetchall()
    trung_binh=[round(sum(i)/3, 2) for i in Grade]
    if sort_by=="TrungBinh":
        if Class is None:
            c.execute("SELECT ID, Lop, HoTen, {}, {}, {} FROM Student ORDER BY ID;".format(subject1, subject2, subject3))
        else:
            c.execute("SELECT ID, Lop, HoTen, {}, {}, {} FROM Student WHERE Lop = ? ORDER BY ID;".format(subject1, subject2, subject3), (Class,))
    else:
        if Class is None:
            c.execute("SELECT ID, Lop, HoTen, {}, {}, {} FROM Student ORDER BY {};".format(subject1, subject2, subject3, sort_by))
        else:
            c.execute("SELECT ID, Lop, HoTen, {}, {}, {} FROM Student WHERE Lop = ? ORDER BY {};".format(subject1, subject2, subject3, sort_by), (Class,))
    Table=c.fetchall()
    for i in range(len(Table)):
        Table[i]=list(Table[i])
        Table[i].append(trung_binh[i])
    if sort_by=="TrungBinh":
        Table.sort(key=lambda x: x[6])
    return Table
def Get_average(Class=None, subject="TrungBinh"):
    if Class is None:
        c.execute("SELECT {} FROM Student;".format(subject))
    else:
        c.execute("SELECT {} FROM Student WHERE Lop = ?;".format(subject), (Class,))
    grades=[i[0] for i in c.fetchall()]
    if len(grades)==0:
        return 0
    return round(statistics.mean(grades), 2)
def Get_high_median(Class=None, subject="TrungBinh"):
    if Class is None:
        c.execute("SELECT {} FROM Student ORDER BY {};".format(subject, subject))
    else:
        c.execute("SELECT {} FROM Student WHERE Lop = ? ORDER BY {};".format(subject, subject), (Class,))
    grades=[i[0] for i in c.fetchall()]
    if len(grades)==0:
        return 0
    elif len(grades)==1:
        return round(grades[0], 2)
    middle_index=len(grades)//2
    return round(statistics.median(grades[middle_index:]), 2)
def Get_low_median(Class=None, subject="TrungBinh"):
    if Class is None:
        c.execute("SELECT {} FROM Student ORDER BY {};".format(subject, subject))
    else:
        c.execute("SELECT {} FROM Student WHERE Lop = ? ORDER BY {};".format(subject, subject), (Class,))
    grades=[i[0] for i in c.fetchall()]
    if len(grades)==0:
        return 0
    elif len(grades)==1:
        return round(grades[0], 2)
    middle_index=len(grades)//2
    return round(statistics.median(grades[:middle_index]), 2)
def Get_variance(Class=None, subject="TrungBinh"):
    if Class is None:
        c.execute("SELECT {} FROM Student;".format(subject))
    else:
        c.execute("SELECT {} FROM Student WHERE Lop = ?;".format(subject), (Class,))
    grades=[i[0] for i in c.fetchall()]
    if len(grades)==0:
        return 0
    return round(statistics.variance(grades), 2)
def Get_outlier(Class=None, subject="TrungBinh"):
    Q1=Get_low_median(Class, subject)
    Q3=Get_high_median(Class, subject)
    IQR=Q3-Q1
    lower_bound=Q1-1.5*IQR
    upper_bound=Q3+1.5*IQR
    if Class is None:
        c.execute("SELECT {} FROM Student;".format(subject))
    else:
        c.execute("SELECT {} FROM Student WHERE Lop = ?;".format(subject), (Class,))
    grades=[i[0] for i in c.fetchall()]
    upper_outliers=[i for i in grades if i > upper_bound]
    lower_outliers=[i for i in grades if i < lower_bound]
    return [upper_outliers, lower_outliers]
conn.commit()
if __name__ == "__main__":
    Ensure_connection()