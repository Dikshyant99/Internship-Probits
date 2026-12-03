def get_grade(marks: int) -> str:
    """Return the letter grade for marks between 0 and 100."""
    if marks >= 80:
        return "A"
    elif marks >= 60:
        return "B"
    elif marks >= 40:
        return "C"
    else:
        return "F"


if __name__ == "__main__":
    while True:
        text = input("Enter marks (q to quit): ")

        if text == "q":
            print("Goodbye!")
            break

        try:
            marks = int(text)
        except ValueError:
            print("Please enter a number.")
            continue

        if marks < 0 or marks > 100:
            print("Marks must be between 0 and 100.")
            continue

        print(f"Grade: {get_grade(marks)}")