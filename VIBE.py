"""Student Grade Calculator using a list of student dictionaries."""

import os
import sys


FILE_NAME = "student_grades.txt"


def calculate_grade(average):
    """Return the letter grade for an average score."""
    if average >= 90:
        return "A"
    if average >= 80:
        return "B"
    if average >= 70:
        return "C"
    if average >= 60:
        return "D"
    return "F"


def load_students(file_name=FILE_NAME):
    """Load student records, reporting malformed lines and file errors."""
    students = []
    try:
        with open(file_name, "r", encoding="utf-8") as file:
            for line_number, line in enumerate(file, start=1):
                fields = line.rstrip("\n").split("|")
                if len(fields) != 7:
                    print(f"Skipping invalid record on line {line_number}.")
                    continue
                try:
                    test1, test2, test3, average = map(float, fields[2:6])
                    if not all(0 <= score <= 100 for score in (test1, test2, test3)):
                        raise ValueError
                except ValueError:
                    print(f"Skipping invalid record on line {line_number}.")
                    continue

                calculated_average = (test1 + test2 + test3) / 3
                students.append(
                    {
                        "name": fields[0],
                        "id": fields[1],
                        "test1": test1,
                        "test2": test2,
                        "test3": test3,
                        "average": calculated_average,
                        "grade": calculate_grade(calculated_average),
                    }
                )
    except FileNotFoundError:
        return students
    except OSError as error:
        print(f"Could not load student records: {error}")
    return students


def save_students(students, file_name=FILE_NAME):
    """Save all records in pipe-delimited format."""
    try:
        with open(file_name, "w", encoding="utf-8") as file:
            for student in students:
                file.write(
                    f"{student['name']}|{student['id']}|"
                    f"{student['test1']:.2f}|{student['test2']:.2f}|"
                    f"{student['test3']:.2f}|{student['average']:.2f}|"
                    f"{student['grade']}\n"
                )
    except OSError as error:
        print(f"Could not save student records: {error}")
        return False
    return True


def get_menu_choice():
    """Read a menu choice, accepting the Escape key when using a terminal."""
    if not sys.stdin.isatty():
        return input("Choose an option (or type ESC to save and exit): ").strip()

    if os.name == "nt":
        import msvcrt

        print("Choose an option (or press Esc to save and exit): ", end="", flush=True)
        choice = msvcrt.getwch()
        if choice == "\x1b":
            print()
            return "ESC"
        print(choice)
        return choice.strip()

    import termios
    import tty

    print("Choose an option (or press Esc to save and exit): ", end="", flush=True)
    file_descriptor = sys.stdin.fileno()
    previous_settings = termios.tcgetattr(file_descriptor)
    try:
        tty.setraw(file_descriptor)
        choice = sys.stdin.read(1)
    finally:
        termios.tcsetattr(file_descriptor, termios.TCSADRAIN, previous_settings)
    print()
    return "ESC" if choice == "\x1b" else choice.strip()


def prompt_text(prompt):
    """Read a non-empty text value that can be stored in the file format."""
    while True:
        value = input(prompt).strip()
        if not value:
            print("This field cannot be blank.")
        elif "|" in value or "\n" in value:
            print("Please do not use the | character in this field.")
        else:
            return value


def prompt_score(test_number):
    """Read one test score in the range from 0 to 100."""
    while True:
        try:
            score = float(input(f"Enter Test {test_number} score (0-100): "))
        except ValueError:
            print("Please enter a valid number.")
            continue
        if 0 <= score <= 100:
            return score
        print("The score must be between 0 and 100.")


def add_student(students):
    """Prompt for a student and append the calculated record."""
    print("\nAdd Student")
    name = prompt_text("Student name: ")
    student_id = prompt_text("Student ID: ")
    scores = [prompt_score(number) for number in range(1, 4)]
    average = sum(scores) / len(scores)
    students.append(
        {
            "name": name,
            "id": student_id,
            "test1": scores[0],
            "test2": scores[1],
            "test3": scores[2],
            "average": average,
            "grade": calculate_grade(average),
        }
    )
    print(f"Record added. Average: {average:.2f}, Grade: {calculate_grade(average)}")


def display_students(students):
    """Display every student in a formatted table."""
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
        max(len(headers[index]), *(len(row[index]) for row in rows))
        for index in range(len(headers))
    ]
    print()
    print(" | ".join(header.ljust(widths[index]) for index, header in enumerate(headers)))
    print("-+-".join("-" * width for width in widths))
    for row in rows:
        print(" | ".join(value.ljust(widths[index]) for index, value in enumerate(row)))


def display_statistics(students):
    """Print the highest, lowest, and class average scores."""
    if not students:
        print("\nClass statistics are unavailable because there are no records.")
        return

    averages = [student["average"] for student in students]
    highest = max(students, key=lambda student: student["average"])
    lowest = min(students, key=lambda student: student["average"])
    class_average = sum(averages) / len(averages)
    print("\nClass Statistics")
    print(f"Highest average: {highest['average']:.2f} ({highest['name']})")
    print(f"Lowest average:  {lowest['average']:.2f} ({lowest['name']})")
    print(f"Class average:  {class_average:.2f}")


def search_student(students):
    """Find and display records whose names contain the search text."""
    if not students:
        print("\nNo student records to search.")
        return

    search_name = input("\nEnter a name to search for: ").strip().casefold()
    matches = [
        student for student in students if search_name in student["name"].casefold()
    ]
    if matches:
        display_students(matches)
    else:
        print("No matching student found.")


def main():
    students = load_students()
    if students:
        print(f"Loaded {len(students)} student record(s) from {FILE_NAME}.")
    else:
        print("No saved student records found.")

    while True:
        print("\nStudent Grade Calculator")
        print("1. Add new student")
        print("2. Display all students")
        print("3. Search student by name")
        print("4. View class statistics")
        print("5. Save and exit (or press Esc)")
        choice = get_menu_choice()

        if choice.upper() in ("ESC", "5"):
            save_students(students)
            print("Records saved. Goodbye!")
            break
        if choice == "1":
            add_student(students)
            save_students(students)
        elif choice == "2":
            display_students(students)
        elif choice == "3":
            search_student(students)
        elif choice == "4":
            display_statistics(students)
        else:
            print("Invalid option. Please choose 1, 2, 3, 4, 5, or press Esc.")


if __name__ == "__main__":
    main()
