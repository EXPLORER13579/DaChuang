import csv
import random
import math
from datetime import datetime, timedelta

# 全局参数
Num_Students = 1000  # 规定总人数
Max_follow = 50

# 基础数据定义
Genders = ["男", "女"]  # 新增：性别
Grades = ["大一", "大二", "大三", "大四", "研一", "研二", "研三", "博士"]  # 年级
Majors = ["计算机", "新闻", "会计", "美术", "通信", "医学", "法学", "土木", "英语", "生物", "电气", "体育"]  # 专业
Interest = ["绘画", "编程", "动漫", "足球", "羽毛球", "音乐", "天文", "围棋", "缝纫", "骑行", "剪纸", "种植", "机械",
            "舞蹈", "跑步"]  # 爱好

# 标签分组定义 - 所有标签均为可选，没有任何标签类别是必选的
label_groups = {
    "社交倾向": ["社恐星人", "社交牛逼症", "社交普通型"],
    "作息习惯": ["熬夜的神", "早睡早起", "作息规律"],
    "性格表现": ["高冷", "可爱", "温和"],
    "兴趣爱好": ["吃货", "宅属性"],
    "特长标签": ["镇圈大佬", "段子手", "技术大牛", "运动达人"]
}

# 互斥标签列表 - 只有当选择时才需要互斥
mutually_exclusive_sets = [
    ["社恐星人", "社交牛逼症", "社交普通型"],
    ["熬夜的神", "早睡早起", "作息规律"],
    ["高冷", "可爱", "温和"]
]

# 模拟时间轴起点 (例如：秋季开学)
START_DATE = datetime(2024, 9, 1)


def assign_labels():
    """标签分配逻辑"""
    assigned_labels = []
    selected_groups = set()

    for exclusive_set in mutually_exclusive_sets:
        if random.random() < 0.5:
            label = random.choice(exclusive_set)
            assigned_labels.append(label)
            selected_groups.add(tuple(sorted(exclusive_set)))

    if random.random() < 0.3:
        available_hobbies = label_groups["兴趣爱好"]
        num_hobbies = random.randint(1, len(available_hobbies))
        assigned_labels.extend(random.sample(available_hobbies, num_hobbies))

    if random.random() < 0.4:
        available_skills = label_groups["特长标签"]
        num_skills = random.randint(1, min(2, len(available_skills)))
        assigned_labels.extend(random.sample(available_skills, num_skills))

    assigned_labels = list(set(assigned_labels))

    if not assigned_labels and random.random() < 0.1:
        all_labels = [label for sublist in label_groups.values() for label in sublist]
        if all_labels:
            assigned_labels.append(random.choice(all_labels))

    return " ".join(assigned_labels) if assigned_labels else "无标签"


def calculate_grade_proximity(grade1, grade2):
    """年级亲近度计算函数"""
    grade_order = {grade: i for i, grade in enumerate(Grades)}
    if grade1 not in grade_order or grade2 not in grade_order:
        return 0.0

    diff = abs(grade_order[grade1] - grade_order[grade2])
    if diff == 0:
        return 1.0
    elif diff == 1:
        return 0.6
    elif diff == 2:
        return 0.3
    elif diff == 3:
        return 0.1
    else:
        return 0.0


def calculate_connection_probability(student1_info, student2_info):
    """连接概率计算函数"""
    grade_prob = calculate_grade_proximity(student1_info['grade'], student2_info['grade'])
    major_prob = 0.7 if student1_info['major'] == student2_info['major'] else 0.0

    interests1 = set(student1_info['interests'].split())
    interests2 = set(student2_info['interests'].split())
    common_interests = len(interests1.intersection(interests2))

    if common_interests == 0:
        interest_prob = 0.0
    elif common_interests == 1:
        interest_prob = 0.1
    elif common_interests == 2:
        interest_prob = 0.3
    else:
        interest_prob = 0.5

    labels1, labels2 = student1_info['labels'], student2_info['labels']
    label_prob = 0.0
    if labels1 != "无标签" and labels2 != "无标签":
        common_labels = len(set(labels1.split()).intersection(set(labels2.split())))
        if common_labels > 0:
            label_prob = min(0.1 + (common_labels - 1) * 0.05, 0.2)

    base_prob = 0.05
    weights = [0.4, 0.3, 0.2, 0.1]
    components = [grade_prob, major_prob, interest_prob, label_prob]
    weighted_sum = sum(w * c for w, c in zip(weights, components))
    total_prob = base_prob + weighted_sum * 0.7

    return min(max(total_prob, 0.05), 0.8)


def generate_timestamp(student1_info, student2_info):
    """
    生成时间戳，模拟 Hawkes 过程（事件激发/阵发性）
    """
    interests1 = set(student1_info['interests'].split())
    interests2 = set(student2_info['interests'].split())
    common_interests = len(interests1.intersection(interests2))

    is_same_major = student1_info['major'] == student2_info['major']
    is_same_grade = student1_info['grade'] == student2_info['grade']

    # 基础随机时间（一天内的随机时分秒）
    random_time = timedelta(hours=random.randint(7, 23),
                            minutes=random.randint(0, 59),
                            seconds=random.randint(0, 59))

    rand_val = random.random()

    if is_same_major and is_same_grade and rand_val < 0.7:
        # 70%的概率发生在开学迎新周 (Day 0 - Day 14)
        day_offset = random.randint(0, 14)
    elif common_interests > 0 and rand_val < 0.8:
        # 80%的概率发生在社团招新周 (Day 15 - Day 30)
        day_offset = random.randint(15, 30)
    else:
        # 其他关系，在整个学期随机发生 (Day 0 - Day 120)
        day_offset = random.randint(0, 120)

    # 如果有“熬夜的神”标签，时间可能推迟到凌晨
    if "熬夜的神" in student1_info['labels'] or "熬夜的神" in student2_info['labels']:
        if random.random() < 0.5:
            random_time = timedelta(hours=random.randint(0, 3),
                                    minutes=random.randint(0, 59))

    final_time = START_DATE + timedelta(days=day_offset) + random_time
    return final_time.strftime("%Y-%m-%d %H:%M:%S")


def analyze_connection_probabilities():
    """分析不同情况下的连接概率"""
    print("📊 不同情况下的连接概率分析")
    print("=" * 60)
    cases = [
        ("同专业同年级", 1.0, 0.7, 0.3, 0.1),
        ("同专业相邻年级", 0.6, 0.7, 0.3, 0.1),
        ("同专业相差两年级", 0.3, 0.7, 0.1, 0.0),
        ("同专业相差更多年级", 0.0, 0.7, 0.0, 0.0),
        ("同年级不同专业", 1.0, 0.0, 0.3, 0.1),
        ("不同年级不同专业有共同兴趣", 0.3, 0.0, 0.3, 0.0),
        ("不同年级不同专业无共同点", 0.0, 0.0, 0.0, 0.0),
    ]

    base_prob = 0.05
    weights = [0.4, 0.3, 0.2, 0.1]
    for case_name, grade, major, interest, label in cases:
        weighted_sum = weights[0] * grade + weights[1] * major + weights[2] * interest + weights[3] * label
        total_prob = min(max(base_prob + weighted_sum * 0.7, 0.05), 0.8)
        print(f"{case_name:20s}: {total_prob:.2f} ({total_prob * 100:.0f}%)")


def generate_data():
    students_info = {}
    print("开始生成学生信息...")

    # ==========================================
    # 1. 生成用户信息
    # ==========================================
    with open('users.csv', 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['uid', 'info'])

        for uid in range(1, Num_Students + 1):
            gender = random.choice(Genders)
            g = random.choice(Grades)
            m = random.choice(Majors)

            num_interests = random.randint(1, 5)
            i = " ".join(random.sample(Interest, k=num_interests))
            l = assign_labels()

            info = f"性别:{gender},年级:{g},专业:{m},爱好:{i},标签:{l}"
            writer.writerow([uid, info])

            students_info[uid] = {
                'uid': uid,
                'gender': gender,
                'grade': g,
                'major': m,
                'interests': i,
                'labels': l
            }

    print(f"✅ 学生信息生成完毕！共生成 {Num_Students} 名学生数据\n")
    analyze_connection_probabilities()
    print("\n开始生成带时间戳的社交网络关系...")

    # ==========================================
    # 2. 核心逻辑：模拟并收集所有边
    # ==========================================
    connections_count = 0
    student_connections = {uid: 0 for uid in range(1, Num_Students + 1)}
    connection_types = {
        'same_major_same_grade': 0,
        'same_major_diff_grade': 0,
        'same_grade_diff_major': 0,
        'diff_major_diff_grade': 0
    }

    all_edges = []

    for source in range(1, Num_Students + 1):
        labels_list = students_info[source]['labels'].split() if students_info[source]['labels'] != "无标签" else []

        if "社交牛逼症" in labels_list:
            base_follow = random.randint(20, 40)
        elif "社恐星人" in labels_list:
            base_follow = random.randint(5, 15)
        elif "社交普通型" in labels_list:
            base_follow = random.randint(10, 25)
        else:
            base_follow = random.randint(8, 20)

        grade_factor = {
            "大一": 0.7, "大二": 0.9, "大三": 1.1, "大四": 1.3,
            "研一": 1.2, "研二": 1.3, "研三": 1.4, "博士": 1.5
        }
        base_follow = int(base_follow * grade_factor.get(students_info[source]['grade'], 1.0))
        Num_target = min(base_follow, Max_follow)

        targets = []
        attempts = 0
        max_attempts = Num_Students * 3

        same_major_same_grade = [u for u, info in students_info.items() if
                                 info['major'] == students_info[source]['major'] and info['grade'] ==
                                 students_info[source]['grade'] and u != source]
        same_major_diff_grade = [u for u, info in students_info.items() if
                                 info['major'] == students_info[source]['major'] and info['grade'] !=
                                 students_info[source]['grade'] and u != source]
        same_grade_diff_major = [u for u, info in students_info.items() if
                                 info['major'] != students_info[source]['major'] and info['grade'] ==
                                 students_info[source]['grade'] and u != source]

        random.shuffle(same_major_same_grade)
        random.shuffle(same_major_diff_grade)
        random.shuffle(same_grade_diff_major)

        while len(targets) < Num_target and attempts < max_attempts:
            r = random.random()
            if r < 0.4 and same_major_same_grade:
                pool, connection_type = same_major_same_grade, 'same_major_same_grade'
            elif r < 0.7 and same_major_diff_grade:
                pool, connection_type = same_major_diff_grade, 'same_major_diff_grade'
            elif r < 0.9 and same_grade_diff_major:
                pool, connection_type = same_grade_diff_major, 'same_grade_diff_major'
            else:
                t = random.randint(1, Num_Students)
                pool, connection_type = [t] if t != source else [], 'diff_major_diff_grade'

            if pool:
                t = random.choice(pool)
                if t != source and t not in targets:
                    prob = calculate_connection_probability(students_info[source], students_info[t])
                    if random.random() < prob:
                        targets.append(t)
                        connection_types[connection_type] += 1

                        # 生成时间戳并统一存入 all_edges
                        timestamp = generate_timestamp(students_info[source], students_info[t])
                        all_edges.append((source, t, timestamp))

                        student_connections[source] += 1
                        connections_count += 1

                        # 从候选池移除以避免重复
                        if connection_type == 'same_major_same_grade' and t in same_major_same_grade:
                            same_major_same_grade.remove(t)
                        elif connection_type == 'same_major_diff_grade' and t in same_major_diff_grade:
                            same_major_diff_grade.remove(t)
                        elif connection_type == 'same_grade_diff_major' and t in same_grade_diff_major:
                            same_grade_diff_major.remove(t)
            attempts += 1

    # ==========================================
    # 3. 生成基于时间的表：edges_time.csv
    # ==========================================
    print("正在导出 edges_time.csv (全局时间线排序)...")
    # 按照 timestamp 升序排序
    all_edges_time = sorted(all_edges, key=lambda x: x[2])

    with open('edges_time.csv', 'w', newline='', encoding='utf-8') as f_time:
        writer_time = csv.writer(f_time)
        # 把 timestamp 放第一列，直观展示每个时间点谁加了谁
        writer_time.writerow(['timestamp', 'source_id', 'target_id'])
        for source, target, timestamp in all_edges_time:
            writer_time.writerow([timestamp, source, target])

    # ==========================================
    # 4. 生成基于ID的表：edges_ID.csv
    # ==========================================
    print("正在导出 edges_ID.csv (按源节点ID排序，同行按时间记录)...")
    # 优先按 source ID 升序，再按 timestamp 升序
    all_edges_id = sorted(all_edges, key=lambda x: (x[0], x[2]))

    # 初始化每个人的记录字典
    id_records = {uid: [] for uid in range(1, Num_Students + 1)}
    for source, target, timestamp in all_edges_id:
        # 格式化为： 目标ID(时间戳)
        id_records[source].append(f"关注:{target}({timestamp})")

    with open('edges_ID.csv', 'w', newline='', encoding='utf-8') as f_id:
        writer_id = csv.writer(f_id)
        # 表头：首列是源ID，后续为时序关注记录
        writer_id.writerow(['Source_ID', 'Following_Records_Chronological...'])

        for source in range(1, Num_Students + 1):
            records = id_records[source]
            if records:
                # 把 ID 放在第一列，该 ID 的所有有序记录平铺在这一行的后续列中
                writer_id.writerow([source] + records)
            else:
                writer_id.writerow([source, "无关注记录"])

    # ==========================================
    # 5. 打印统计信息
    # ==========================================
    print(f"\n✅ 社交网络数据导出完毕！")
    print(f"📊 统计信息:")
    print(f"   总共生成了 {connections_count} 条带时间戳的关注关系")
    print(f"   平均每个学生关注 {connections_count / Num_Students:.2f} 人")

    if connections_count > 0:
        print(f"\n🔗 连接类型分布:")
        for conn_type, count in connection_types.items():
            percentage = (count / connections_count) * 100
            type_name = {
                'same_major_same_grade': '同专业同年级',
                'same_major_diff_grade': '同专业不同年级',
                'same_grade_diff_major': '同年级不同专业',
                'diff_major_diff_grade': '完全不同'
            }[conn_type]
            print(f"   {type_name}: {count:4d} 条 ({percentage:5.1f}%)")

    generate_statistics(students_info, student_connections, connection_types)
    return students_info, student_connections, connection_types


def generate_statistics(students_info, student_connections, connection_types):
    """生成数据统计信息"""
    pass


if __name__ == "__main__":
    print("🎓 大学生社交网络数据生成器 (时序 & 社区推荐版)")
    print("=" * 60)
    print("新增特性:")
    print("  1. 增加了性别维度 (对齐50维特征输入)")
    print("  2. 双表输出：全局时间线表 (edges_time) 与 个人轨迹表 (edges_ID)")
    print("  3. 引入 Hawkes 过程模拟 (迎新季与社团招新季的好友爆发)")
    print("=" * 60)

    students_info, student_connections, connection_types = generate_data()