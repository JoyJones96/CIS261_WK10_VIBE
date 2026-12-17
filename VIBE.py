#Joy Jones
#CIS261
#WK10 VIBE Coding

import math
import sys

STUDENT_FILE = "student_grades.txt"


def calculate_grade(average):
    if average >= 90:
        return "A"
    if average >= 80:
        return "B"
    if average >= 70:
        return "C"
    if average >= 60:
        return "D"
    return "F"


def make_student(name, student_id, scores):
    average = sum(scores) / len(scores)
    return {
        "name": name,
        "id": student_id,
        "test1": scores[0],
        "test2": scores[1],
        "test3": scores[2],
        "average": average,
        "grade": calculate_grade(average),
    }


def load_students():
    students = []
    try:
        with open(STUDENT_FILE, "r", encoding="utf-8") as file:
            for line_number, line in enumerate(file, start=1):
                if not line.strip():
                    continue
                fields = line.rstrip("\r\n").split("|")
                if len(fields) != 7:
                    print(f"Skipping invalid record on line {line_number}.")
                    continue
                try:
                    scores = [float(value) for value in fields[2:5]]
                except ValueError:
                    print(f"Skipping record with invalid scores on line {line_number}.")
                    continue
                if not fields[0].strip() or not fields[1].strip() or any(
                    not math.isfinite(score) or not 0 <= score <= 100
                    for score in scores
                ):
                    print(f"Skipping invalid record on line {line_number}.")
                    continue
                students.append(make_student(fields[0], fields[1], scores))
    except FileNotFoundError:
        print(f"No saved records found. Records will be saved to {STUDENT_FILE}.")
    except (OSError, UnicodeError) as error:
        print(f"Could not load {STUDENT_FILE}: {error}")
    return students


def save_students(students):
    try:
        with open(STUDENT_FILE, "w", encoding="utf-8") as file:
            for student in students:
                file.write(
                    f"{student['name']}|{student['id']}|"
                    f"{student['test1']:.2f}|{student['test2']:.2f}|"
                    f"{student['test3']:.2f}|{student['average']:.2f}|"
                    f"{student['grade']}\n"
                )
    except (OSError, UnicodeError) as error:
        print(f"Could not save {STUDENT_FILE}: {error}")
        return False
    print(f"Saved {len(students)} student record(s) to {STUDENT_FILE}.")
    return True


def get_nonempty_field(prompt):
    while True:
        value = input(prompt).strip()
        if not value:
            print("This field cannot be empty.")
        elif "|" in value or "\n" in value or "\r" in value:
            print("The | character and line breaks cannot be used.")
        else:
            return value


def get_test_score(test_number):
    while True:
        value = input(f"Enter Test {test_number} score (0-100): ").strip()
        try:
            score = float(value)
        except ValueError:
            print("Please enter a valid number.")
            continue
        if not math.isfinite(score) or not 0 <= score <= 100:
            print("Score must be between 0 and 100.")
            continue
        return score


def add_student(students):
    print("\nAdd Student")
    name = get_nonempty_field("Student name: ")
    student_id = get_nonempty_field("Student ID: ")
    scores = [get_test_score(number) for number in range(1, 4)]
    student = make_student(name, student_id, scores)
    students.append(student)
    print(f"Added {name}: average {student['average']:.2f}, grade {student['grade']}.")
    save_students(students)


def display_students(students):
    if not students:
        print("\nNo student records to display.")
        return
    headers = ("Name", "ID", "Test 1", "Test 2", "Test 3", "Average", "Grade")
    rows = [
        (
            student["name"],
            student["id"],
            f"{student['test1']:.2f}",
            f"{student['test2']:.2f}",
            f"{student['test3']:.2f}",
            f"{student['average']:.2f}",
            student["grade"],
        )
        for student in students
    ]
    widths = [
        max(len(header), *(len(row[index]) for row in rows))
        for index, header in enumerate(headers)
    ]
    separator = "-+-".join("-" * width for width in widths)
    print()
    print(" | ".join(header.ljust(widths[index]) for index, header in enumerate(headers)))
    print(separator)
    for row in rows:
        print(" | ".join(value.ljust(widths[index]) for index, value in enumerate(row)))


def display_class_statistics(students):
    if not students:
        print("\nNo student records are available for statistics.")
        return
    highest = max(students, key=lambda student: student["average"])
    lowest = min(students, key=lambda student: student["average"])
    class_average = sum(student["average"] for student in students) / len(students)
    grade_counts = {}
    for student in students:
        grade = student["grade"]
        grade_counts[grade] = grade_counts.get(grade, 0) + 1
    print("\nClass Statistics")
    print(f"Highest average: {highest['average']:.2f} ({highest['name']})")
    print(f"Lowest average:  {lowest['average']:.2f} ({lowest['name']})")
    print(f"Class average:   {class_average:.2f}")
    print("Grade distribution:")
    for grade in ("A", "B", "C", "D", "F"):
        if grade in grade_counts:
            print(f"  {grade}: {grade_counts[grade]}")


def search_student(students):
    search_name = input("\nEnter a student name to search for: ").strip().casefold()
    if not search_name:
        print("Please enter a name to search for.")
        return
    matches = [
        student for student in students
        if search_name in student["name"].casefold()
    ]
    if matches:
        print(f"\nFound {len(matches)} matching student record(s):")
        display_students(matches)
    else:
        print("No matching student was found.")


def read_menu_choice():
    prompt = "Select an option (press ESC to exit): "
    if not sys.stdin.isatty():
        return input(prompt).strip().casefold()

    if sys.platform == "win32":
        import msvcrt

        print(prompt, end="", flush=True)
        characters = []
        while True:
            character = msvcrt.getwch()
            if character == "\x1b":
                print()
                return "\x1b"
            if character in ("\r", "\n"):
                print()
                return "".join(characters).strip().casefold()
            if character in ("\b", "\x7f"):
                if characters:
                    characters.pop()
                    print("\b \b", end="", flush=True)
            elif character.isprintable():
                characters.append(character)
                print(character, end="", flush=True)

    import termios
    import tty

    print(prompt, end="", flush=True)
    file_descriptor = sys.stdin.fileno()
    terminal_settings = termios.tcgetattr(file_descriptor)
    try:
        tty.setraw(file_descriptor)
        characters = []
        while True:
            character = sys.stdin.read(1)
            if character == "\x1b":
                print()
                return "\x1b"
            if character in ("\r", "\n"):
                print()
                return "".join(characters).strip().casefold()
            if character in ("\b", "\x7f"):
                if characters:
                    characters.pop()
                    print("\b \b", end="", flush=True)
            elif character.isprintable():
                characters.append(character)
                print(character, end="", flush=True)
    finally:
        termios.tcsetattr(file_descriptor, termios.TCSADRAIN, terminal_settings)


def main():
    students = load_students()
    print(f"Loaded {len(students)} student record(s).")
    while True:
        print(
            "\nStudent Grade Calculator\n"
            "1. Add New Student\n"
            "2. Display All Students\n"
            "3. Search Student by Name\n"
            "4. View Class Statistics\n"
            "5. Save and Exit (or press ESC)"
        )
        try:
            choice = read_menu_choice()
        except EOFError:
            print("\nInput closed. Saving records before exit.")
            save_students(students)
            break
        if choice in ("\x1b", "esc"):
            save_students(students)
            print("Goodbye!")
            break
        if choice == "1":
            add_student(students)
        elif choice == "2":
            display_students(students)
        elif choice == "3":
            search_student(students)
        elif choice == "4":
            display_class_statistics(students)
        elif choice == "5":
            save_students(students)
            print("Goodbye!")
            break
        else:
            print("Invalid option. Choose 1-5 or press ESC to exit.")


if __name__ == "__main__":
    main()