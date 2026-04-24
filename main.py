import random
import re
import os
import time


# ================= CORE =================

def clear():
    os.system('cls' if os.name == 'nt' else 'clear')


mapping = {
    "1": "A", "2": "B", "3": "C", "4": "D",
    "A": "A", "B": "B", "C": "C", "D": "D",
}


# ================= LOAD DATA =================

def get_exam_sets():
    files = os.listdir()
    exams = {}

    for f in files:
        match = re.match(r'question(.+)\.txt$', f)
        if match:
            suffix = match.group(1)
            q_file = f
            a_file = f"answers{suffix}.txt"

            if a_file in files:
                exams[suffix] = {
                    "question": q_file,
                    "answer": a_file
                }

    return exams


def load_questions(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    questions = []
    raw = re.split(r'Câu \d+:', content)[1:]

    for i, q in enumerate(raw, start=1):
        lines = [x.strip() for x in q.split('\n') if x.strip()]

        # tìm vị trí bắt đầu của A
        option_index = None
        for idx, line in enumerate(lines):
            if re.match(r'^[A-D]\.', line):
                option_index = idx
                break

        if option_index is None or len(lines) < option_index + 4:
            continue

        # 👉 FIX CHÍNH Ở ĐÂY
        question_text = "\n".join(lines[:option_index])
        options = lines[option_index:option_index + 4]

        questions.append({
            "id": i,
            "question": question_text,
            "options": options
        })

    return questions


def load_answers(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    answers = {}
    pairs = re.findall(r'(\d+)([A-D])', content)

    for num, ans in pairs:
        answers[int(num)] = ans

    return answers


# ================= UI =================

def choose_exam(exams):
    clear()
    print("===== CHỌN BÀI =====\n")

    keys = sorted(exams.keys())

    for i, k in enumerate(keys, 1):
        name = k.strip("_")
        print(f"{i}. {name}")

    while True:
        choice = input("\nChọn bài: ")

        if choice.isdigit():
            idx = int(choice) - 1
            if 0 <= idx < len(keys):
                return exams[keys[idx]]

        print("❌ Chọn sai!")


def choose_question_count(total):
    print("\n===== CHỌN SỐ CÂU =====")
    print(f"1. Làm full ({total} câu)")
    print("2. Chọn số câu")

    choice = input("Chọn: ")

    if choice == "2":
        while True:
            num = input("Nhập số câu: ")
            if num.isdigit() and 1 <= int(num) <= total:
                return int(num)
            print("❌ Không hợp lệ!")

    return total


# ================= QUIZ =================

def get_user_answer():
    while True:
        user_input = input("👉 Đáp án (A/B/C/D hoặc 1/2/3/4): ").strip().upper()
        if user_input in mapping:
            return mapping[user_input]
        print("❌ Nhập sai!")


def quiz(questions, answers, shuffle=False, limit=None):
    if shuffle:
        questions = random.sample(questions, len(questions))

    if limit:
        questions = questions[:limit]

    correct = 0
    wrong = 0

    for i, q in enumerate(questions, 1):
        clear()

        print(f"===== CÂU {i}/{len(questions)} =====\n")
        print(q["question"], "\n")

        for opt in q["options"]:
            print(opt)

        print("\n----------------------")

        user = get_user_answer()
        correct_answer = answers.get(q["id"])

        if user == correct_answer:
            print("\n✅ Đúng!")
            correct += 1
        else:
            print(f"\n❌ Sai! Đáp án đúng: {correct_answer}")
            wrong += 1

        input("\n👉 Nhấn Enter để sang câu tiếp...")
    show_result(correct, wrong)


def show_result(correct, wrong):
    clear()
    total = correct + wrong
    percent = round(correct / total * 100, 2) if total else 0

    print("===== KẾT QUẢ =====\n")
    print(f"✅ Đúng: {correct}")
    print(f"❌ Sai: {wrong}")
    print(f"📊 Tỷ lệ: {percent}%")

    input("\nNhấn Enter để quay lại menu...")


# ================= MAIN =================

def main():
    exams = get_exam_sets()

    if not exams:
        print("❌ Không tìm thấy bộ đề!")
        return

    while True:
        clear()
        print("===== MENU =====\n")
        print("1. Luyện tập tuần tự")
        print("2. Luyện tập random")
        print("3. Thoát\n")

        choice = input("Chọn: ")

        if choice in ["1", "2"]:
            exam = choose_exam(exams)

            questions = load_questions(exam["question"])
            answers = load_answers(exam["answer"])

            if not questions:
                print("❌ File câu hỏi lỗi!")
                time.sleep(1.5)
                continue

            limit = choose_question_count(len(questions))

            quiz(
                questions,
                answers,
                shuffle=(choice == "2"),
                limit=limit
            )

        elif choice == "3":
            print("Bye bro 😎")
            break

        else:
            print("❌ Sai rồi!")
            time.sleep(1)


if __name__ == "__main__":
    main()