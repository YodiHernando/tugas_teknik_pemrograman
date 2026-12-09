"""
Teknik Pemrograman - Tugas Kelompok
Soal 4: Sistem Penggajian Karyawan (console app)

Bonus:
  +5  data karyawan disimpan/dibaca dari file .txt (employees.txt)
  +5  fitur tambahan: hapus karyawan (menu 6)
"""

# ---------------------------------------------------------------
# Constants (payroll rules from Section E)
# ---------------------------------------------------------------
WORK_DAYS = 22
TRANSPORT_RATE = 25000
OVERTIME_RATE = 30000
MAX_PAID_OVERTIME = 20
MAX_OVERTIME_INPUT = 60
LATE_FINE = 20000
ATTENDANCE_BONUS = 300000
BPJS_PERCENT = 2
SP1_LATE_LIMIT = 3
MANAGER_NAME = "Manager"
DATA_FILE = "employees.txt"   # file for saving employee data (bonus)

# ---------------------------------------------------------------
# Required lists (Section C)
# ---------------------------------------------------------------
# [position, base_salary, position_allowance]
positions = [
    ["Staff", 4400000, 500000],
    ["Supervisor", 6600000, 1000000],
    ["Manager", 11000000, 2500000],
]

# [emp_id, name, position_index, days_present, late_count, overtime_hours]
employees = [
    ["E001", "Andi", 0, 22, 0, 10],
    ["E002", "Siti", 1, 20, 2, 0],
    ["E003", "Budi", 0, 18, 5, 25],
    ["E004", "Rina", 2, 22, 1, 0],
    ["E005", "Dewi", 0, 21, 0, 4],
]

# [emp_id, gross, deductions, net_salary] - updated every time a slip is calculated
payslips = []


# ---------------------------------------------------------------
# Input / formatting helper functions
# ---------------------------------------------------------------
def format_rupiah(amount):
    """Return an integer amount formatted like Rp4.400.000."""
    return "Rp" + "{:,}".format(int(round(amount))).replace(",", ".")


def read_number(prompt, min_value, max_value):
    """Ask for an integer until the user types a valid number in range.
    Used repeatedly everywhere a number is needed (no crash on letters)."""
    while True:
        text = input(prompt).strip()
        try:
            value = int(text)
        except ValueError:
            print("  Input harus berupa angka bulat. Coba lagi.")
            continue  # skip the range check, ask again
        if value < min_value or value > max_value:
            print(f"  Angka harus antara {min_value} sampai {max_value}.")
            continue
        return value


def is_valid_id_format(emp_id):
    """ID must be the letter E followed by exactly 3 digits."""
    return len(emp_id) == 4 and emp_id[0] == "E" and emp_id[1:].isdigit()


def find_employee(emp_id):
    """Return the index of the employee in the list, or -1 if not found."""
    for index in range(len(employees)):
        if employees[index][0] == emp_id:
            return index
    return -1


def ask_employee_index():
    """Ask for an employee ID and return its index, or -1 if not found."""
    emp_id = input("Masukkan ID karyawan (contoh E001): ").strip().upper()
    index = find_employee(emp_id)
    if index == -1:
        print(f"  Karyawan dengan ID '{emp_id}' tidak ditemukan.")
    return index


def choose_position():
    """Show a numbered list of positions and return the chosen index."""
    print("Pilih jabatan:")
    for number in range(len(positions)):
        print(f"  {number + 1}. {positions[number][0]}")
    choice = read_number("Nomor jabatan: ", 1, len(positions))
    return choice - 1


# ---------------------------------------------------------------
# File storage (bonus): one employee per line, fields split by "|"
# ---------------------------------------------------------------
def save_employees():
    """Write all employees to DATA_FILE so data survives closing the program."""
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as file:
            for emp in employees:
                file.write("|".join(str(item) for item in emp) + "\n")
    except OSError:
        print("  Peringatan: data tidak berhasil disimpan ke file.")


def load_employees():
    """Read employees from DATA_FILE. If the file does not exist yet,
    keep the initial data from Section C. Broken lines are skipped."""
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            lines = file.readlines()
    except OSError:
        return  # no file yet -> use initial data

    loaded = []
    for line in lines:
        parts = line.strip().split("|")
        if len(parts) != 6:
            continue  # skip broken line
        try:
            row = [parts[0], parts[1], int(parts[2]), int(parts[3]),
                   int(parts[4]), int(parts[5])]
        except ValueError:
            continue
        if row[2] < 0 or row[2] >= len(positions):
            continue  # unknown position index
        loaded.append(row)

    employees[:] = loaded  # replace contents, keep the same list object
    print(f"Data dimuat dari {DATA_FILE} ({len(loaded)} karyawan).")


# ---------------------------------------------------------------
# Payroll calculation (one function used by payslip AND summary)
# ---------------------------------------------------------------
def get_allowance_percent(days_present):
    """Position allowance percentage based on attendance."""
    if days_present >= 20:
        return 100
    elif days_present >= 15:
        return 50
    else:
        return 0


def calculate_salary(employee):
    """Calculate every salary component (Section E rules, in order).
    Returns a dictionary with all components."""
    emp_id, name, pos_index, present, late, overtime = employee
    position_name, base_salary, base_allowance = positions[pos_index]

    # 1. absence deduction
    absence_days = WORK_DAYS - present
    absence_deduction = absence_days * (base_salary // WORK_DAYS)

    # 2. position allowance
    allowance_percent = get_allowance_percent(present)
    allowance = base_allowance * allowance_percent // 100

    # 3. transport
    transport = TRANSPORT_RATE * present

    # 4. overtime (max 20 paid hours, Manager gets none)
    if position_name == MANAGER_NAME:
        paid_overtime = 0
    elif overtime > MAX_PAID_OVERTIME:
        paid_overtime = MAX_PAID_OVERTIME
    else:
        paid_overtime = overtime
    overtime_pay = paid_overtime * OVERTIME_RATE

    # 5. late deduction and SP1
    late_deduction = late * LATE_FINE
    has_sp1 = late > SP1_LATE_LIMIT

    # 6. attendance bonus
    if present == WORK_DAYS and late == 0:
        bonus = ATTENDANCE_BONUS
    else:
        bonus = 0

    # 7. BPJS
    bpjs = base_salary * BPJS_PERCENT // 100

    # 8. net salary
    net_salary = (base_salary - absence_deduction + allowance + transport
                  + overtime_pay + bonus - late_deduction - bpjs)

    gross = base_salary + allowance + transport + overtime_pay + bonus
    deductions = absence_deduction + late_deduction + bpjs

    return {
        "emp_id": emp_id, "name": name, "position": position_name,
        "base_salary": base_salary, "absence_days": absence_days,
        "absence_deduction": absence_deduction,
        "allowance_percent": allowance_percent, "allowance": allowance,
        "present": present, "transport": transport,
        "overtime": overtime, "paid_overtime": paid_overtime,
        "overtime_pay": overtime_pay, "late": late,
        "late_deduction": late_deduction, "has_sp1": has_sp1,
        "bonus": bonus, "bpjs": bpjs, "gross": gross,
        "deductions": deductions, "net_salary": net_salary,
    }


def update_payslips(result):
    """Save/replace the payslip row [emp_id, gross, deductions, net_salary]."""
    row = [result["emp_id"], result["gross"], result["deductions"],
           result["net_salary"]]
    for index in range(len(payslips)):
        if payslips[index][0] == row[0]:
            payslips[index] = row
            return
    payslips.append(row)


# ---------------------------------------------------------------
# Menu features
# ---------------------------------------------------------------
def show_menu():
    print("\n===== SISTEM PENGGAJIAN KARYAWAN =====")
    print("1. Lihat karyawan")
    print("2. Tambah karyawan")
    print("3. Input / ubah presensi")
    print("4. Cetak slip gaji")
    print("5. Rekap penggajian")
    print("6. Hapus karyawan")
    print("0. Keluar")


def show_employees():
    print("\n--- Daftar Karyawan ---")
    if len(employees) == 0:
        print("Belum ada data karyawan.")
        return
    print(f"{'ID':<6}{'Nama':<12}{'Jabatan':<12}{'Hadir':>6}{'Telat':>7}{'Lembur':>8}")
    print("-" * 51)
    for emp in employees:
        print(f"{emp[0]:<6}{emp[1]:<12}{positions[emp[2]][0]:<12}"
              f"{emp[3]:>6}{emp[4]:>7}{emp[5]:>8}")


def add_employee():
    print("\n--- Tambah Karyawan ---")
    while True:
        emp_id = input("ID karyawan (format E + 3 angka, contoh E006): ").strip().upper()
        if not is_valid_id_format(emp_id):
            print("  Format ID salah. Harus huruf E diikuti 3 angka.")
            continue
        if find_employee(emp_id) != -1:
            print("  ID sudah dipakai. Gunakan ID lain.")
            continue
        break

    name = ""
    while name == "":
        name = input("Nama karyawan: ").strip()
        if name == "":
            print("  Nama tidak boleh kosong.")
        elif "|" in name:
            print("  Nama tidak boleh memakai karakter '|'.")
            name = ""

    pos_index = choose_position()
    employees.append([emp_id, name, pos_index, 0, 0, 0])  # initial attendance 0
    save_employees()
    print(f"  Karyawan {name} ({emp_id}) berhasil ditambahkan.")


def input_attendance():
    print("\n--- Input / Ubah Presensi ---")
    index = ask_employee_index()
    if index == -1:
        return
    emp = employees[index]
    print(f"Karyawan: {emp[1]}")

    present = read_number(f"Hari hadir (0-{WORK_DAYS}): ", 0, WORK_DAYS)
    late = read_number(f"Jumlah terlambat (0-{present}): ", 0, present)
    overtime = read_number(f"Jam lembur (0-{MAX_OVERTIME_INPUT}): ", 0,
                           MAX_OVERTIME_INPUT)

    emp[3] = present
    emp[4] = late
    emp[5] = overtime
    save_employees()
    print("  Presensi berhasil disimpan.")


def print_payslip_text(result):
    """Print every income and deduction component of one payslip."""
    print("\n" + "=" * 46)
    print(f"SLIP GAJI - {result['name']} ({result['emp_id']}) - {result['position']}")
    print("=" * 46)
    lines = [
        ("Gaji pokok", result["base_salary"], ""),
        (f"Potongan tidak hadir ({result['absence_days']} hr)",
         result["absence_deduction"], "-"),
        (f"Tunjangan jabatan ({result['allowance_percent']}%)",
         result["allowance"], "+"),
        (f"Transport ({result['present']} hr)", result["transport"], "+"),
    ]
    if result["position"] == MANAGER_NAME:
        lines.append(("Lembur (Manager tidak dibayar)", 0, "+"))
    elif result["overtime"] > result["paid_overtime"]:
        lines.append((f"Lembur ({result['overtime']} jam, dibayar "
                      f"{result['paid_overtime']})", result["overtime_pay"], "+"))
    else:
        lines.append((f"Lembur ({result['overtime']} jam)",
                      result["overtime_pay"], "+"))
    if result["bonus"] > 0:
        lines.append(("Bonus kehadiran", result["bonus"], "+"))
    lines.append((f"Potongan terlambat ({result['late']}x)",
                  result["late_deduction"], "-"))
    lines.append(("BPJS (2%)", result["bpjs"], "-"))

    for label, amount, sign in lines:
        print(f"{label:<32}{sign}{format_rupiah(amount):>13}")
    print("-" * 46)
    print(f"{'GAJI BERSIH':<33}{format_rupiah(result['net_salary']):>13}")
    if result["has_sp1"]:
        print("Catatan: SP1")


def print_payslip():
    print("\n--- Cetak Slip Gaji ---")
    index = ask_employee_index()
    if index == -1:
        return
    result = calculate_salary(employees[index])
    update_payslips(result)
    print_payslip_text(result)


def show_summary():
    print("\n--- Rekap Penggajian ---")
    if len(employees) == 0:
        print("Belum ada data karyawan, rekap belum bisa dibuat.")
        return

    results = []
    for emp in employees:
        result = calculate_salary(emp)  # same function as the payslip
        update_payslips(result)
        results.append(result)

    print(f"{'ID':<6}{'Nama':<12}{'Jabatan':<12}{'Gaji Bersih':>15}")
    print("-" * 45)
    total = 0
    best = results[0]
    sp1_names = []
    bonus_names = []
    for result in results:
        print(f"{result['emp_id']:<6}{result['name']:<12}{result['position']:<12}"
              f"{format_rupiah(result['net_salary']):>15}")
        total += result["net_salary"]
        if result["net_salary"] > best["net_salary"]:
            best = result
        if result["has_sp1"]:
            sp1_names.append(result["name"])
        if result["bonus"] > 0:
            bonus_names.append(result["name"])

    average = total / len(results)  # len(results) > 0, checked above
    print("-" * 45)
    print(f"Total gaji  : {format_rupiah(total)}")
    print(f"Rata-rata   : {format_rupiah(average)}")
    print(f"Tertinggi   : {best['name']} ({format_rupiah(best['net_salary'])})")
    print("SP1         : " + (", ".join(sp1_names) if sp1_names else "-"))
    print("Bonus hadir : " + (", ".join(bonus_names) if bonus_names else "-"))


def delete_employee():
    """Extra feature: remove an employee (and their payslip row) after confirmation."""
    print("\n--- Hapus Karyawan ---")
    index = ask_employee_index()
    if index == -1:
        return
    emp = employees[index]
    answer = input(f"Yakin hapus {emp[1]} ({emp[0]})? (y/n): ").strip().lower()
    if answer != "y":
        print("  Penghapusan dibatalkan.")
        return

    for row_index in range(len(payslips)):
        if payslips[row_index][0] == emp[0]:
            payslips.pop(row_index)
            break
    employees.pop(index)
    save_employees()
    print(f"  Karyawan {emp[1]} ({emp[0]}) berhasil dihapus.")


# ---------------------------------------------------------------
# Main program
# ---------------------------------------------------------------
def main():
    load_employees()
    while True:
        show_menu()
        choice = read_number("Pilih menu (0-6): ", 0, 6)
        if choice == 0:
            print("Terima kasih. Program selesai.")
            break
        elif choice == 1:
            show_employees()
        elif choice == 2:
            add_employee()
        elif choice == 3:
            input_attendance()
        elif choice == 4:
            print_payslip()
        elif choice == 5:
            show_summary()
        elif choice == 6:
            delete_employee()


main()
