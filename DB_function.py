import sqlite3
import Class_hocsinh
import prettytable
import statistics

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

def Create_table(table_name):
    """
    table_name: str
    """
    with conn:
        c.execute("""CREATE TABLE IF NOT EXISTS {} (
            ID INTEGER PRIMARY KEY,
            Ho TEXT,
            Ten TEXT,
            Toan REAL,
            Van REAL,
            Ly REAL,
            Hoa REAL,
            Anh REAL,
            Su REAL,
            CongNghe REAL,
            TrungBinh REAL
        );""".format(table_name))

def Insert_data(table_name, hoc_sinh):
    """
    table_name: str
    hoc_sinh: Class_hocsinh.HocSinh
    """
    Info=[hoc_sinh.id, hoc_sinh.ho, hoc_sinh.ten, hoc_sinh.toan, hoc_sinh.van, hoc_sinh.ly, hoc_sinh.hoa, hoc_sinh.anh, hoc_sinh.su, hoc_sinh.cong_nghe]
    trung_binh=sum(Info[3:])/len(Info[3:])
    Info.append(trung_binh)
    with conn:
        c.execute("""INSERT INTO {} (ID, Ho, Ten, Toan, Van, Ly, Hoa, Anh, Su, CongNghe, TrungBinh) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);""".format(table_name),
                  (Info[0], Info[1], Info[2], Info[3], Info[4], Info[5], Info[6], Info[7], Info[8], Info[9], Info[10]))

def Get_table_list():
    """
    return: list of str
    """
    c.execute("SELECT name FROM sqlite_master WHERE type='table';")
    return [table[0] for table in c.fetchall()]

def Get_table_data(table_name, sort_by=None):
    """
    table_name: str
    sort_by: str or None
    return: list of tuples
    """
    if sort_by is not None:
        c.execute("SELECT * FROM {} ORDER BY {};".format(table_name, sort_by))
    else:
        c.execute("SELECT * FROM {};".format(table_name))
    return c.fetchall()

def Get_ID_list(table_name):
    """
    table_name: str
    return: list of int
    """
    c.execute("SELECT ID FROM {};".format(table_name))
    return [i[0] for i in c.fetchall()]

def Delete_table(table_name):
    """
    table_name: str
    """
    with conn:
        c.execute("DROP TABLE IF EXISTS {};".format(table_name))

def Update_data(table_name, ID, Toan=-1, Van=-1, Ly=-1, Hoa=-1, Anh=-1, Su=-1, CongNghe=-1):
    """
    table_name: str
    ID: int
    Toan, Van, Ly, Hoa, Anh, Su, CongNghe: float
    """
    with conn:
        if Toan != -1:
            c.execute("UPDATE {} SET Toan = ? WHERE ID = ?;".format(table_name), (Toan, ID))
        if Van != -1:
            c.execute("UPDATE {} SET Van = ? WHERE ID = ?;".format(table_name), (Van, ID))
        if Ly != -1:
            c.execute("UPDATE {} SET Ly = ? WHERE ID = ?;".format(table_name), (Ly, ID))
        if Hoa != -1:
            c.execute("UPDATE {} SET Hoa = ? WHERE ID = ?;".format(table_name), (Hoa, ID))
        if Anh != -1:
            c.execute("UPDATE {} SET Anh = ? WHERE ID = ?;".format(table_name), (Anh, ID))
        if Su != -1:
            c.execute("UPDATE {} SET Su = ? WHERE ID = ?;".format(table_name), (Su, ID))
        if CongNghe != -1:
            c.execute("UPDATE {} SET CongNghe = ? WHERE ID = ?;".format(table_name), (CongNghe, ID))
        for i in Get_table_data(table_name):
            if i[0] == ID:
                trung_binh = round(sum(i[3:10]) / 7, 2)
                c.execute("UPDATE {} SET TrungBinh = ? WHERE ID = ?;".format(table_name), (trung_binh, ID))

def Delete_data(table_name, ID):
    """
    table_name: str
    ID: int
    """
    with conn:
        c.execute("DELETE FROM {} WHERE ID = ?;".format(table_name), (ID,))

def Get_3_subjects(table_name, subject1, subject2, subject3, sort_by="ID"):
    """
    table_name: str
    subject1, subject2, subject3: str
    sort_by: str
    return: list of tuples
    """
    if sort_by=="TrungBinh":
        c.execute("SELECT {}, {}, {} FROM {} ORDER BY ID;".format(subject1, subject2, subject3, table_name))
    else:
        c.execute("SELECT {}, {}, {} FROM {} ORDER BY {};".format(subject1, subject2, subject3, table_name, sort_by))
    Grade=c.fetchall()
    trung_binh=[round(sum(i)/3, 2) for i in Grade]
    if sort_by=="TrungBinh":
        c.execute("SELECT ID, Ho, Ten, {}, {}, {} FROM {} ORDER BY ID;".format(subject1, subject2, subject3, table_name))
    else:
        c.execute("SELECT ID, Ho, Ten, {}, {}, {} FROM {} ORDER BY {};".format(subject1, subject2, subject3, table_name, sort_by))
    Table=c.fetchall()
    for i in range(len(Table)):
        Table[i]=list(Table[i])
        Table[i].append(trung_binh[i])
    if sort_by=="TrungBinh":
        Table.sort(key=lambda x: x[6])
    return Table

def Get_average(table_name, subject):
    """
    table_name: str
    subject: str
    return: float
    """
    c.execute("SELECT {} FROM {};".format(subject, table_name))
    grades=[i[0] for i in c.fetchall()]
    return round(statistics.mean(grades), 2)

def Get_median(table_name, subject):
    """
    table_name: str
    subject: str
    return: float
    """
    c.execute("SELECT {} FROM {};".format(subject, table_name))
    grades=[i[0] for i in c.fetchall()]
    return round(statistics.median(grades), 2)

def Get_high_median(table_name, subject):
    """
    table_name: str
    subject: str
    return: float
    """
    c.execute("SELECT {} FROM {};".format(subject, table_name))
    grades=[i[0] for i in c.fetchall()]
    return round(statistics.median_high(grades), 2)

def Get_low_median(table_name, subject):
    """
    table_name: str
    subject: str
    return: float
    """
    c.execute("SELECT {} FROM {};".format(subject, table_name))
    grades=[i[0] for i in c.fetchall()]
    return round(statistics.median_low(grades), 2)

def Get_variance(table_name, subject):
    """
    table_name: str
    subject: str
    return: float
    """
    c.execute("SELECT {} FROM {};".format(subject, table_name))
    grades=[i[0] for i in c.fetchall()]
    return round(statistics.variance(grades), 2)

conn.commit()



if __name__=="__main__":
    table_list=Get_table_list()

    while True:
        working_table=None
        action=input("Chon hoat dong: \n[1] Tao bang\n[2] Mo bang\n[3] Xem danh sach bang\n[4] Thoat\n=> ")

        if action=="1":
            table_name=input("\nNhap ten bang: ")
            if table_name in table_list:
                print("\nBang da ton tai.")
                continue
            Create_table(table_name)
            if table_name not in table_list:
                table_list.append(table_name)


        elif action=="2":

            while working_table is None:
                print("\nDanh sach bang hien co: ")
                print(table_list,)
                set_table=input("\nNhap ten bang: ")
                if set_table in table_list:
                    working_table=set_table
                else:
                    print("\nBang khong ton tai.")
                    if input("Nhap lai ten bang? [y/n]: ")=="n":
                        break

            ID_list=Get_ID_list(working_table)
            
            while working_table is not None:

                action2=input("\nChon hoat dong: \n[1] Them du lieu\n[2] Xem du lieu\n[3] Xoa bang\n[4] Cap nhat du lieu\n[5] Xoa du lieu\n[6] Xem diem 3 mon\n[7] Tinh_toan_1_mon\n[8] Tro ve\n=> ")

                if action2=="1":
                    Du_lieu=list(input("\nNhap du lieu hoc sinh (id, ho, ten, toan, van, ly, hoa, anh, su, cong nghe) cach nhau boi dau phay\n=> ").split(","))
                    if len(Du_lieu)!=10:
                        print("\nDu lieu khong hop le.")
                        continue
                    if int(Du_lieu[0]) in ID_list:
                        print("\nID da ton tai.")
                        continue
                    HocSinh=Class_hocsinh.HocSinh(int(Du_lieu[0]), Du_lieu[1], Du_lieu[2], float(Du_lieu[3]), float(Du_lieu[4]), float(Du_lieu[5]), float(Du_lieu[6]), float(Du_lieu[7]), float(Du_lieu[8]), float(Du_lieu[9]))
                    Insert_data(working_table, HocSinh)

                elif action2=="2":
                    Sort_id=input("\nSap xep theo: [1] ID [2] Ho [3] Ten [4] Toan\n[5] Van [6] Ly [7] Hoa [8] Anh\n[9] Su [10] Cong nghe [11] Trung binh\n=> ")
                    if Sort_id=="1":
                        Sort="ID"
                    elif Sort_id=="2":
                        Sort="Ho"
                    elif Sort_id=="3": 
                        Sort="Ten"
                    elif Sort_id=="4":
                        Sort="Toan"
                    elif Sort_id=="5":
                        Sort="Van"
                    elif Sort_id=="6":
                        Sort="Ly"
                    elif Sort_id=="7":
                        Sort="Hoa"
                    elif Sort_id=="8":
                        Sort="Anh"
                    elif Sort_id=="9":
                        Sort="Su"
                    elif Sort_id=="10":
                        Sort="CongNghe"
                    elif Sort_id=="11":
                        Sort="TrungBinh"
                    else:
                        print("\nDu lieu khong hop le.")
                        continue
                    table_data=Get_table_data(working_table, Sort)
                    table=prettytable.PrettyTable()
                    table.field_names=["ID", "Ho", "Ten", "Toan", "Van", "Ly", "Hoa", "Anh", "Su", "Cong nghe", "Trung binh"]
                    for row in table_data:
                        row=list(row)
                        row[10]=round(row[10], 2)
                        table.add_row(row)
                    print(table)

                elif action2=="3":
                    Delete_table(working_table)
                    table_list.remove(working_table)
                    working_table=None
                    break

                elif action2=="4":
                    ID=int(input("\nNhap ID hoc sinh can cap nhat: "))
                    if ID not in Get_ID_list(working_table):
                        print("\nID khong ton tai.")
                        continue
                    Grade=list(map(float, input("Nhap diem moi (toan,ly,hoa,anh,su,cong nghe) (nhap -1 neu khong muon cap nhat,cach nhau boi dau phay)\n=> ").split(",")))
                    if len(Grade)!=7:
                        print("\nDu lieu khong hop le.")
                        continue
                    Update_data(working_table, ID, Toan=Grade[0] if Grade[0] != -1 else -1, Van=Grade[1] if Grade[1] != -1 else -1, Ly=Grade[2] if Grade[2] != -1 else -1, Hoa=Grade[3] if Grade[3] != -1 else -1, Anh=Grade[4] if Grade[4] != -1 else -1, Su=Grade[5] if Grade[5] != -1 else -1, CongNghe=Grade[6] if Grade[6] != -1 else -1)
                
                elif action2=="5":
                    ID=int(input("\nNhap ID hoc sinh can xoa: "))
                    if ID not in Get_ID_list(working_table):
                        print("\nID khong ton tai.")
                        continue
                    Delete_data(working_table, ID)

                elif action2=="6":
                    subjects=input("\nNhap 3 mon hoc can xem (Toan, Van, Ly, Hoa, Anh, Su, CongNghe) cach nhau boi dau phay\n=> ").split(",")
                    if len(subjects)!=3:
                        print("\nDu lieu khong hop le.")
                        continue
                    Sort_id=input("\nSap xep theo: [1] ID [2] Ho [3] Ten [4] mon 1 \n[5] mon 2 [6] mon 3 [7] Trung binh\n=> ")
                    if Sort_id=="1":
                        Sort="ID"
                    elif Sort_id=="2":
                        Sort="Ho"
                    elif Sort_id=="3": 
                        Sort="Ten"
                    elif Sort_id=="4":
                        Sort=subjects[0]
                    elif Sort_id=="5":
                        Sort=subjects[1]
                    elif Sort_id=="6":
                        Sort=subjects[2]
                    elif Sort_id=="7":
                        Sort="TrungBinh"
                    else:
                        print("\nDu lieu khong hop le.")
                        continue
                    table_data=Get_3_subjects(working_table, subjects[0], subjects[1], subjects[2], Sort)
                    table=prettytable.PrettyTable()
                    table.field_names=["ID", "Ho", "Ten", subjects[0], subjects[1], subjects[2], "Trung binh"]
                    for row in table_data:
                        row=list(row)
                        row[6]=round(row[6], 2)
                        table.add_row(row)
                    print(table)

                elif action2=="7":
                    subject=input("\nNhap mon hoc can tinh toan (Toan, Van, Ly, Hoa, Anh, Su, CongNghe, TrungBinh)\n=> ")
                    if subject not in ["Toan", "Van", "Ly", "Hoa", "Anh", "Su", "CongNghe", "TrungBinh"]:
                        print("\nDu lieu khong hop le.")
                        continue
                    average=Get_average(working_table, subject)
                    median=Get_median(working_table, subject)
                    high_median=Get_high_median(working_table, subject)
                    low_median=Get_low_median(working_table, subject)
                    variance=Get_variance(working_table, subject)
                    print("\nTrung binh: {}\nTrung_vi: {}\nTu_phan_vi_3: {}\nTu_phan_vi_1: {}\nDo_lech_chuan: {}".format(average, median, high_median, low_median, variance))
                elif action2=="8":
                    break

        elif action=="3":
            print("Danh sach bang hien co: ")
            for table in table_list:
                print(table)

        elif action=="4":
            break

conn.close()