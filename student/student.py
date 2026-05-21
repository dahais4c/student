import json
import os
import random

students = []
courses = ["语文", "数学", "英语", "科学"]
data_file = "students_data.json"

def load_data():
    global students
    if os.path.exists(data_file):
        f = open(data_file, 'r', encoding='utf-8')
        students = json.load(f)
        f.close()
        print("数据加载成功！共加载", len(students), "名学生")
    else:
        print("未找到数据文件，将创建新数据")
        students = []

def save_data():
    f = open(data_file, 'w', encoding='utf-8')
    json.dump(students, f, ensure_ascii=False, indent=2)
    f.close()
    print("数据保存成功！")

def add_student():
    print("\n=== 添加学生 ===")
    name = input("请输入学生姓名：")
    if name == "":
        print("姓名不能为空！")
        return

    while True:
        sid = input("请输入学号：")
        if sid == "":
            print("学号不能为空！")
            continue
        exists = False
        for s in students:
            if s["sid"] == sid:
                exists = True
                break
        if exists:
            print("学号已存在，请重新输入！")
        else:
            break

    gender = input("请输入性别（男/女）：")
    age = input("请输入年龄：")
    if age == "":
        age = 0
    else:
        age = int(age)

    scores = {}
    for c in courses:
        s = input(f"请输入{c}成绩：")
        if s == "":
            scores[c] = 0
        else:
            scores[c] = float(s)

    student = {
        "sid": sid,
        "name": name,
        "gender": gender,
        "age": age,
        "scores": scores
    }
    students.append(student)
    save_data()
    print(f"学生 {name} 添加成功！")

def delete_student():
    print("\n=== 删除学生 ===")
    sid = input("请输入要删除学生的学号：")
    for i in range(len(students)):
        if students[i]["sid"] == sid:
            students.pop(i)
            save_data()
            print("删除成功！")
            return
    print("未找到该学号的学生！")

def update_student():
    print("\n=== 修改学生信息 ===")
    sid = input("请输入学生学号：")
    for s in students:
        if s["sid"] == sid:
            print(f"当前信息：姓名={s['name']}, 性别={s['gender']}, 年龄={s['age']}")
            new_name = input("请输入新姓名（留空保持不变）：")
            if new_name:
                s["name"] = new_name
            new_gender = input("请输入新性别（留空保持不变）：")
            if new_gender:
                s["gender"] = new_gender
            new_age = input("请输入新年龄（留空保持不变）：")
            if new_age:
                s["age"] = int(new_age)

            print("修改成绩（留空保持不变）：")
            for c in courses:
                new_score = input(f"请输入{c}新成绩：")
                if new_score:
                    s["scores"][c] = float(new_score)

            save_data()
            print("修改成功！")
            return
    print("未找到该学生！")

def query_student():
    print("\n=== 查询学生 ===")
    print("1. 按学号查询")
    print("2. 按姓名查询")
    choice = input("请选择：")

    if choice == "1":
        sid = input("请输入学号：")
        for s in students:
            if s["sid"] == sid:
                print_student_info(s)
                return
        print("未找到！")
    elif choice == "2":
        name = input("请输入姓名：")
        found = []
        for s in students:
            if s["name"] == name:
                found.append(s)
        if found:
            for s in found:
                print_student_info(s)
        else:
            print("未找到！")
    else:
        print("无效选择！")

def print_student_info(s):
    print("-" * 50)
    print(f"学号：{s['sid']}")
    print(f"姓名：{s['name']}")
    print(f"性别：{s['gender']}")
    print(f"年龄：{s['age']}")
    print("成绩：")
    total = 0
    for c in courses:
        score = s['scores'].get(c, 0)
        total += score
        print(f"  {c}: {score}")
    avg = total / len(courses)
    print(f"总分：{total}")
    print(f"平均分：{avg:.2f}")
    print("-" * 50)

def show_all_students():
    print("\n=== 所有学生列表 ===")
    if not students:
        print("暂无学生数据")
        return
    print("-" * 80)
    print(
        f"{'学号':<10} {'姓名':<10} {'性别':<6} {'年龄':<6} {'语文':<8} {'数学':<8} {'英语':<8} {'科学':<8} {'总分':<8} {'平均分':<8}")
    print("-" * 80)
    for s in students:
        total = sum(s['scores'].get(c, 0) for c in courses)
        avg = total / len(courses)
        print(f"{s['sid']:<10} {s['name']:<10} {s['gender']:<6} {s['age']:<6} "
              f"{s['scores'].get('语文', 0):<8} {s['scores'].get('数学', 0):<8} "
              f"{s['scores'].get('英语', 0):<8} {s['scores'].get('科学', 0):<8} "
              f"{total:<8} {avg:<8.2f}")
    print("-" * 80)

def statistics():
    print("\n=== 成绩统计分析 ===")
    if not students:
        print("暂无数据")
        return

    for c in courses:
        scores_list = []
        for s in students:
            score = s['scores'].get(c, 0)
            scores_list.append(score)

        if scores_list:
            max_score = max(scores_list)
            min_score = min(scores_list)
            avg_score = sum(scores_list) / len(scores_list)

            pass_num = 0
            excellent_num = 0
            for score in scores_list:
                if score >= 60:
                    pass_num += 1
                if score >= 85:
                    excellent_num += 1
            pass_rate = pass_num / len(scores_list) * 100
            excellent_rate = excellent_num / len(scores_list) * 100

            print(f"\n{c}科目统计：")
            print(f"  最高分：{max_score}")
            print(f"  最低分：{min_score}")
            print(f"  平均分：{avg_score:.2f}")
            print(f"  及格率：{pass_rate:.1f}%")
            print(f"  优秀率：{excellent_rate:.1f}%")

    all_scores = []
    for s in students:
        total = sum(s['scores'].get(c, 0) for c in courses)
        all_scores.append(total)

    if all_scores:
        avg_class = sum(all_scores) / len(all_scores) / len(courses)
        print(f"\n班级整体情况：")
        print(f"  班级平均分：{avg_class:.2f}")
        print(f"  学生人数：{len(students)}")

def ranking():
    print("\n=== 成绩排名 ===")
    if not students:
        print("暂无数据")
        return

    student_totals = []
    for s in students:
        total = sum(s['scores'].get(c, 0) for c in courses)
        student_totals.append((s, total))

    for i in range(len(student_totals)):
        for j in range(i + 1, len(student_totals)):
            if student_totals[i][1] < student_totals[j][1]:
                student_totals[i], student_totals[j] = student_totals[j], student_totals[i]

    print("-" * 60)
    print(f"{'排名':<6} {'学号':<10} {'姓名':<10} {'总分':<8} {'平均分':<8}")
    print("-" * 60)
    for idx, (s, total) in enumerate(student_totals, 1):
        avg = total / len(courses)
        print(f"{idx:<6} {s['sid']:<10} {s['name']:<10} {total:<8} {avg:<8.2f}")
    print("-" * 60)

def export_to_csv():
    print("\n=== 导出CSV文件 ===")
    if not students:
        print("无数据可导出")
        return

    filename = input("请输入文件名（不含扩展名）：")
    if not filename:
        filename = "students_export"
    filename = filename + ".csv"

    f = open(filename, 'w', encoding='utf-8-sig')

    header = ["学号", "姓名", "性别", "年龄"]
    for c in courses:
        header.append(c)
    header.extend(["总分", "平均分"])
    f.write(",".join(header) + "\n")

    for s in students:
        row = [s['sid'], s['name'], s['gender'], str(s['age'])]
        total = 0
        for c in courses:
            score = s['scores'].get(c, 0)
            row.append(str(score))
            total += score
        avg = total / len(courses)
        row.append(str(total))
        row.append(f"{avg:.2f}")
        f.write(",".join(row) + "\n")

    f.close()
    print(f"数据已导出到 {filename}")

def generate_test_data():
    print("\n=== 生成测试数据 ===")
    num = input("请输入生成学生数量：")
    if not num:
        num = 20
    else:
        num = int(num)

    first_names = ["张", "王", "李", "刘", "陈", "杨", "赵", "周", "吴", "郑"]
    last_names = ["明", "伟", "芳", "强", "丽", "华", "军", "敏", "静", "涛"]

    for i in range(num):
        sid = f"2024{1000 + i:03d}"
        name = random.choice(first_names) + random.choice(last_names)
        gender = random.choice(["男", "女"])
        age = random.randint(18, 22)

        scores = {}
        for c in courses:
            scores[c] = random.randint(0, 100)

        student = {
            "sid": sid,
            "name": name,
            "gender": gender,
            "age": age,
            "scores": scores
        }
        students.append(student)

    save_data()
    print(f"成功生成 {num} 条测试数据")

def delete_all():
    print("\n=== 警告：删除所有数据 ===")
    confirm = input("确定要删除所有学生数据吗？(yes/no)：")
    if confirm.lower() == "yes":
        global students
        students = []
        save_data()
        print("所有数据已删除")
    else:
        print("操作取消")

def show_menu():
    print("\n" + "=" * 40)
    print("     学生成绩管理系统")
    print("=" * 40)
    print("1. 添加学生")
    print("2. 删除学生")
    print("3. 修改学生信息")
    print("4. 查询学生")
    print("5. 显示所有学生")
    print("6. 成绩统计分析")
    print("7. 成绩排名")
    print("8. 导出CSV文件")
    print("9. 生成测试数据")
    print("10. 删除所有数据")
    print("0. 退出系统")
    print("=" * 40)

def main():
    load_data()

    while True:
        show_menu()
        choice = input("请输入您的选择：")

        if choice == "1":
            add_student()
        elif choice == "2":
            delete_student()
        elif choice == "3":
            update_student()
        elif choice == "4":
            query_student()
        elif choice == "5":
            show_all_students()
        elif choice == "6":
            statistics()
        elif choice == "7":
            ranking()
        elif choice == "8":
            export_to_csv()
        elif choice == "9":
            generate_test_data()
        elif choice == "10":
            delete_all()
        elif choice == "0":
            print("感谢使用，再见！")
            break
        else:
            print("无效选择，请重新输入！")

if __name__ == "__main__":
    main()