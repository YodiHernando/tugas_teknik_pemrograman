"""
Soal 1: Sistem Pengolahan Nilai Mahasiswa
Aplikasi console untuk mengelola dan menyimpan nilai mahasiswa.
"""

import csv
from pathlib import Path

# Format data: [npm, name, assignment, midterm, final_exam, attendance]
students = [
    ["2531001", "Andi", 80, 75, 88, 14],
    ["2531002", "Siti", 90, 85, 92, 13],
    ["2531003", "Budi", 70, 60, 55, 12],
    ["2531004", "Rina", 85, 78, 80, 9],
    ["2531005", "Dewi", 60, 50, 40, 14],
    ["2531006", "Yoga", 75, 82, 70, 11],
]

# Batas nilai diurutkan dari tertinggi ke terendah.
grade_names = ["A", "A-", "B+", "B", "B-", "C+", "C", "D", "E"]
grade_limits = [85, 80, 75, 70, 65, 60, 55, 45, 0]
grade_count = [0] * len(grade_names)

MAX_SCORE = 100
MAX_ATTENDANCE = 14
MIN_ATTENDANCE = 11
DATA_FILE = Path(__file__).with_name("data_mahasiswa.txt")


# -------------------- Input dan validasi --------------------
def read_int(prompt, minimum, maximum, allow_back=False):
    """Baca bilangan bulat dalam rentang tertentu, ulangi jika tidak valid."""
    while True:
        raw_value = input(prompt).strip()
        if allow_back and raw_value.lower() == "b":
            return None
        try:
            value = int(raw_value)
        except ValueError:
            print("Input harus berupa angka bulat. Coba lagi.")
            continue
        if minimum <= value <= maximum:
            return value
        print(f"Angka harus antara {minimum} dan {maximum}. Coba lagi.")


def read_text(prompt, allow_back=False):
    """Baca teks yang tidak kosong."""
    while True:
        value = input(prompt).strip()
        if allow_back and value.lower() == "b":
            return None
        if value:
            return value
        print("Input tidak boleh kosong. Coba lagi.")


def read_score(component_name, allow_back=False):
    """Baca nilai komponen dari 0 sampai 100."""
    return read_int(
        f"Nilai {component_name} (0-{MAX_SCORE}): ",
        0,
        MAX_SCORE,
        allow_back,
    )


def is_valid_npm(npm):
    """NPM harus terdiri dari tepat tujuh digit."""
    return len(npm) == 7 and npm.isdigit()


def find_student_index(npm):
    """Kembalikan indeks mahasiswa, atau -1 jika tidak ditemukan."""
    for index, student in enumerate(students):
        if student[0] == npm:
            return index
    return -1


def read_new_npm():
    """Baca NPM tujuh digit yang belum terdaftar."""
    while True:
        npm = read_text("NPM (7 digit, ketik b untuk kembali): ", allow_back=True)
        if npm is None:
            return None
        if not is_valid_npm(npm):
            print("NPM harus 7 digit angka. Coba lagi.")
        elif find_student_index(npm) != -1:
            print("NPM sudah terdaftar. Coba lagi.")
        else:
            return npm


def load_students():
    """Muat data dari file; jika belum ada, simpan data awal ke file."""
    if not DATA_FILE.exists():
        if save_students():
            print(f"Data awal disimpan ke {DATA_FILE.name}.")
        return

    loaded_students = []
    used_npms = []
    try:
        with DATA_FILE.open("r", newline="", encoding="utf-8") as data_file:
            for line_number, row in enumerate(csv.reader(data_file), start=1):
                if len(row) != 6:
                    print(f"Baris {line_number} diabaikan: format data tidak valid.")
                    continue
                npm, name = row[0].strip(), row[1].strip()
                try:
                    scores = [int(value) for value in row[2:6]]
                except ValueError:
                    print(f"Baris {line_number} diabaikan: nilai harus berupa angka bulat.")
                    continue
                if (not is_valid_npm(npm) or not name or npm in used_npms
                        or any(value < 0 or value > MAX_SCORE for value in scores[:3])
                        or scores[3] < 0 or scores[3] > MAX_ATTENDANCE):
                    print(f"Baris {line_number} diabaikan: data tidak memenuhi aturan.")
                    continue
                loaded_students.append([npm, name] + scores)
                used_npms.append(npm)
    except (OSError, csv.Error) as error:
        print(f"File data tidak dapat dibaca ({error}). Data awal tetap digunakan.")
        return

    students[:] = loaded_students
    print(f"Berhasil memuat {len(students)} mahasiswa dari {DATA_FILE.name}.")


def save_students():
    """Simpan seluruh data mahasiswa ke file teks berformat CSV."""
    try:
        with DATA_FILE.open("w", newline="", encoding="utf-8") as data_file:
            writer = csv.writer(data_file)
            writer.writerows(students)
    except OSError as error:
        print(f"Gagal menyimpan data ke {DATA_FILE.name}: {error}")
        return False
    return True


# -------------------- Perhitungan --------------------
def calculate_final_score(assignment, midterm, final_exam):
    """Hitung NA dengan bobot 20%, 30%, dan 50%."""
    return round(0.2 * assignment + 0.3 * midterm + 0.5 * final_exam, 2)


def is_attendance_failed(attendance):
    """Kehadiran di bawah 11 pertemuan menyebabkan E otomatis."""
    return attendance < MIN_ATTENDANCE


def get_grade_letter(final_score):
    """Tentukan huruf mutu dengan memeriksa batas dari tertinggi ke terendah."""
    for index, limit in enumerate(grade_limits):
        if final_score >= limit:
            return grade_names[index]
    return grade_names[-1]


def is_passing(letter):
    """C dan huruf yang lebih baik dinyatakan lulus."""
    return grade_names.index(letter) <= grade_names.index("C")


def get_status(letter):
    """Kembalikan keterangan kelulusan."""
    if is_passing(letter):
        return "LULUS"
    else:
        return "TIDAK LULUS"


def get_student_result(student):
    """Kembalikan NA, huruf mutu, dan penanda kegagalan kehadiran."""
    final_score = calculate_final_score(student[2], student[3], student[4])
    attendance_failed = is_attendance_failed(student[5])
    if attendance_failed:
        return final_score, "E", True
    return final_score, get_grade_letter(final_score), False


# -------------------- Tampilan --------------------
def show_menu():
    print("\n" + "=" * 54)
    print("       SISTEM PENGOLAHAN NILAI MAHASISWA")
    print("=" * 54)
    print("1. Lihat daftar nilai")
    print("2. Tambah mahasiswa")
    print("3. Ubah nilai mahasiswa")
    print("4. Cari mahasiswa")
    print("5. Statistik kelas")
    print("6. Peringkat 3 besar")
    print("0. Keluar")
    print("-" * 54)


def print_table_header():
    print(f"{'NPM':<10}{'Nama':<12}{'Tugas':>7}{'UTS':>6}{'UAS':>6}"
          f"{'Hadir':>7}{'NA':>9}  {'Huruf':<16}{'Ket'}")
    print("-" * 88)


def print_student_row(student):
    npm, name, assignment, midterm, final_exam, attendance = student
    final_score, letter, attendance_failed = get_student_result(student)
    letter_text = f"{letter} (kehadiran)" if attendance_failed else letter
    print(f"{npm:<10}{name:<12}{assignment:>7}{midterm:>6}{final_exam:>6}"
          f"{attendance:>7}{final_score:>9.2f}  {letter_text:<16}{get_status(letter)}")


# -------------------- Fitur menu --------------------
def show_students():
    """Tampilkan semua data mahasiswa."""
    if not students:
        print("Belum ada data mahasiswa.")
        return
    print_table_header()
    for student in students:
        print_student_row(student)


def add_student():
    """Validasi dan tambahkan mahasiswa baru ke list."""
    print("\n--- Tambah mahasiswa ---")
    npm = read_new_npm()
    if npm is None:
        print("Penambahan mahasiswa dibatalkan.")
        return

    name = read_text("Nama (ketik b untuk kembali): ", allow_back=True)
    if name is None:
        print("Penambahan mahasiswa dibatalkan.")
        return
    assignment = read_score("tugas", allow_back=True)
    if assignment is None:
        print("Penambahan mahasiswa dibatalkan.")
        return
    midterm = read_score("UTS", allow_back=True)
    if midterm is None:
        print("Penambahan mahasiswa dibatalkan.")
        return
    final_exam = read_score("UAS", allow_back=True)
    if final_exam is None:
        print("Penambahan mahasiswa dibatalkan.")
        return
    attendance = read_int(
        f"Kehadiran (0-{MAX_ATTENDANCE}, ketik b untuk kembali): ",
        0,
        MAX_ATTENDANCE,
        allow_back=True,
    )
    if attendance is None:
        print("Penambahan mahasiswa dibatalkan.")
        return
    students.append([npm, name, assignment, midterm, final_exam, attendance])
    if save_students():
        print(f"{name} ({npm}) berhasil ditambahkan dan disimpan.")


def update_student():
    """Ubah satu nilai atau jumlah kehadiran mahasiswa."""
    print("\n--- Ubah nilai mahasiswa ---")
    npm = read_text("Masukkan NPM: ")
    index = find_student_index(npm)
    if index == -1:
        print("Mahasiswa dengan NPM tersebut tidak ditemukan.")
        return

    student = students[index]
    print(f"Mahasiswa: {student[1]} ({npm})")
    print("1. Tugas   2. UTS   3. UAS   4. Kehadiran")
    choice = read_int("Pilih komponen (1-4): ", 1, 4)
    labels = ["tugas", "UTS", "UAS", "kehadiran"]
    label = labels[choice - 1]
    field_index = choice + 1
    if choice == 4:
        new_value = read_int(f"Kehadiran baru (0-{MAX_ATTENDANCE}): ", 0, MAX_ATTENDANCE)
    else:
        new_value = read_score(label)
    old_value = student[field_index]
    student[field_index] = new_value
    print(f"Nilai {label} {student[1]} diubah dari {old_value} menjadi {new_value}.")
    if save_students():
        print(f"Perubahan tersimpan ke {DATA_FILE.name}.")
    print_table_header()
    print_student_row(student)


def search_students():
    """Cari mahasiswa menggunakan NPM atau potongan nama."""
    print("\n--- Cari mahasiswa ---")
    keyword = read_text("Masukkan NPM atau nama: ").lower()
    matches = []
    for student in students:
        if keyword in student[0].lower() or keyword in student[1].lower():
            matches.append(student)
    if not matches:
        print("Tidak ada mahasiswa yang cocok.")
        return
    print(f"Ditemukan {len(matches)} mahasiswa:")
    print_table_header()
    for student in matches:
        print_student_row(student)


def count_grades():
    """Kosongkan lalu hitung ulang jumlah untuk setiap huruf mutu."""
    for index in range(len(grade_count)):
        grade_count[index] = 0
    for student in students:
        _, letter, _ = get_student_result(student)
        grade_count[grade_names.index(letter)] += 1


def show_statistics():
    """Tampilkan ringkasan nilai, kelulusan, dan distribusi huruf."""
    print("\n--- Statistik kelas ---")
    if not students:
        print("Belum ada data mahasiswa, statistik belum bisa dihitung.")
        return

    total_score = 0
    passed = 0
    first_score = get_student_result(students[0])[0]
    highest_score = lowest_score = first_score
    highest_name = lowest_name = students[0][1]
    for student in students:
        final_score, letter, _ = get_student_result(student)
        total_score += final_score
        if final_score > highest_score:
            highest_score, highest_name = final_score, student[1]
        if final_score < lowest_score:
            lowest_score, lowest_name = final_score, student[1]
        if is_passing(letter):
            passed += 1

    count_grades()
    average = total_score / len(students)
    distribution = []
    for index, count in enumerate(grade_count):
        if count > 0:
            distribution.append(f"{grade_names[index]}={count}")

    print(f"Jumlah mahasiswa : {len(students)}")
    print(f"Rata-rata kelas  : {average:.2f}")
    print(f"Tertinggi        : {highest_name} ({highest_score:.2f})")
    print(f"Terendah         : {lowest_name} ({lowest_score:.2f})")
    print(f"Lulus            : {passed}")
    print(f"Tidak lulus      : {len(students) - passed}")
    print("Distribusi       : " + " ".join(distribution))


def show_top_three():
    """Pilih tiga nilai tertinggi dengan loop, tanpa mengurutkan list."""
    print("\nPERINGKAT 3 BESAR")
    if not students:
        print("Belum ada data mahasiswa.")
        return
    picked_npms = []
    rank = 1
    while rank <= 3:
        best_student = None
        best_score = -1
        for student in students:
            if student[0] in picked_npms:
                continue
            if is_attendance_failed(student[5]):
                continue
            final_score = get_student_result(student)[0]
            if final_score > best_score:
                best_score, best_student = final_score, student
        if best_student is None:
            break
        picked_npms.append(best_student[0])
        print(f"{rank}. {best_student[1]} {best_score:.2f}")
        rank += 1
    if rank == 1:
        print("Tidak ada mahasiswa yang memenuhi syarat peringkat.")


# -------------------- Program utama --------------------
def main():
    """Jalankan menu sampai operator memilih keluar."""
    load_students()
    print("Selamat datang di Sistem Pengolahan Nilai Mahasiswa.")
    while True:
        show_menu()
        choice = read_int("Pilih menu (0-6): ", 0, 6)
        if choice == 0:
            print("Terima kasih, program selesai.")
            break
        elif choice == 1:
            show_students()
        elif choice == 2:
            add_student()
        elif choice == 3:
            update_student()
        elif choice == 4:
            search_students()
        elif choice == 5:
            show_statistics()
        elif choice == 6:
            show_top_three()
        input("\nTekan Enter untuk kembali ke menu...")


main()
