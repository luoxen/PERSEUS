"""
国民体质测定标准（2023年版）核心评分模块
支持：成年人（20-59岁）
"""

# ==================== BMI 评分 ====================
def get_bmi_score(bmi):
    """成年人 BMI 评分（20-59岁通用）"""
    if bmi < 18.5:
        return 60  # 偏瘦
    elif 18.5 <= bmi < 24.0:
        return 100  # 正常
    elif 24.0 <= bmi < 28.0:
        return 60  # 超重
    else:  # bmi >= 28.0
        return 20  # 肥胖

# ==================== 体脂率评分 ====================
BODY_FAT_MALE = {
    (20, 24): (10.3, 17.2, 28.6),
    (25, 29): (11.6, 21.2, 29.7),
    (30, 34): (12.2, 23.3, 30.1),
    (35, 39): (12.7, 23.8, 29.9),
    (40, 44): (13.3, 23.9, 29.7),
    (45, 49): (13.5, 23.8, 29.4),
    (50, 54): (13.6, 23.6, 29.3),
    (55, 59): (13.6, 23.5, 29.4),
}

BODY_FAT_FEMALE = {
    (20, 24): (14.3, 23.9, 31.6),
    (25, 29): (16.2, 25.6, 32.8),
    (30, 34): (17.9, 27.4, 34.0),
    (35, 39): (19.3, 28.6, 34.8),
    (40, 44): (20.6, 29.5, 35.2),
    (45, 49): (21.8, 30.3, 35.8),
    (50, 54): (22.3, 31.1, 36.6),
    (55, 59): (22.6, 31.7, 37.2),
}

def get_age_group(age):
    """根据年龄获取对应的组别 key"""
    if 20 <= age <= 24:
        return (20, 24)
    elif 25 <= age <= 29:
        return (25, 29)
    elif 30 <= age <= 34:
        return (30, 34)
    elif 35 <= age <= 39:
        return (35, 39)
    elif 40 <= age <= 44:
        return (40, 44)
    elif 45 <= age <= 49:
        return (45, 49)
    elif 50 <= age <= 54:
        return (50, 54)
    elif 55 <= age <= 59:
        return (55, 59)
    else:
        return None

def get_body_fat_score(gender, age, body_fat):
    """体脂率评分"""
    age_group = get_age_group(age)
    if age_group is None:
        return None
    
    if gender == "男":
        low, normal, high = BODY_FAT_MALE[age_group]
    else:
        low, normal, high = BODY_FAT_FEMALE[age_group]
    
    if body_fat < low:
        return 60  # 偏低
    elif low <= body_fat <= normal:
        return 100  # 正常
    elif normal < body_fat <= high:
        return 60  # 偏高
    else:
        return 20  # 过高

# ==================== 握力评分 ====================
GRIP_MALE = {
    (20, 24): [29.0, 30.7, 35.5, 38.3, 40.4, 42.4, 44.2, 46.2, 48.4, 51.4, 53.5, 56.6],
    (25, 29): [29.6, 31.4, 36.2, 39.1, 41.3, 43.2, 45.1, 47.1, 49.4, 52.4, 54.4, 57.7],
    (30, 34): [29.9, 31.7, 36.5, 39.3, 41.5, 43.5, 45.4, 47.3, 49.6, 52.5, 54.6, 57.8],
    (35, 39): [29.6, 31.4, 36.2, 38.9, 41.1, 43.1, 44.9, 46.9, 49.1, 51.9, 53.9, 57.0],
    (40, 44): [29.3, 31.1, 35.8, 38.6, 40.8, 42.7, 44.5, 46.5, 48.6, 51.5, 53.4, 56.4],
    (45, 49): [28.9, 30.6, 35.3, 38.0, 40.1, 42.0, 43.8, 45.8, 47.9, 50.7, 52.6, 55.6],
    (50, 54): [28.1, 29.7, 34.2, 36.9, 39.0, 40.8, 42.6, 44.5, 46.7, 49.5, 51.4, 54.5],
    (55, 59): [26.2, 27.8, 32.3, 35.0, 37.1, 39.0, 40.8, 42.7, 44.9, 47.7, 49.6, 52.7],
}

GRIP_FEMALE = {
    (20, 24): [17.3, 18.3, 21.1, 22.9, 24.3, 25.6, 26.9, 28.3, 29.9, 32.0, 33.4, 35.8],
    (25, 29): [17.3, 18.3, 21.2, 22.9, 24.3, 25.6, 26.9, 28.2, 29.8, 31.9, 33.3, 35.6],
    (30, 34): [17.5, 18.6, 21.5, 23.3, 24.7, 26.0, 27.3, 28.6, 30.2, 32.2, 33.7, 36.0],
    (35, 39): [17.6, 18.6, 21.7, 23.5, 24.9, 26.2, 27.5, 28.8, 30.4, 32.4, 33.8, 36.0],
    (40, 44): [17.6, 18.7, 21.8, 23.7, 25.1, 26.4, 27.7, 29.0, 30.5, 32.5, 33.9, 36.2],
    (45, 49): [17.4, 18.5, 21.5, 23.3, 24.7, 26.0, 27.3, 28.6, 30.1, 32.1, 33.5, 35.8],
    (50, 54): [16.8, 17.8, 20.7, 22.4, 23.8, 25.1, 26.3, 27.6, 29.1, 31.1, 32.5, 34.9],
    (55, 59): [16.0, 17.1, 20.0, 21.8, 23.2, 24.4, 25.6, 26.9, 28.4, 30.5, 31.9, 34.2],
}

def get_grip_score(gender, age, grip):
    """握力评分（返回10-100分）"""
    age_group = get_age_group(age)
    if age_group is None:
        return None
    
    thresholds = GRIP_MALE[age_group] if gender == "男" else GRIP_FEMALE[age_group]
    # thresholds = [10分, 30分, 50分, 55分, 60分, 65分, 70分, 75分, 80分, 85分, 90分, 95分, 100分]
    scores = [10, 30, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95, 100]
    
    for i, threshold in enumerate(thresholds):
        if grip < threshold:
            return scores[i]
    return 100

# ==================== 综合评级 ====================
def get_physique_rating(score):
    """根据综合得分返回评级"""
    if score >= 83:
        return "一级（优秀）"
    elif 75 <= score < 83:
        return "二级（良好）"
    elif 60 <= score < 75:
        return "三级（合格）"
    else:
        return "四级（不合格）"

def evaluate_physique(gender, age, height, weight, body_fat=None, grip=None):
    """
    体质评估主函数
    返回：dict { 'bmi_score', 'body_fat_score', 'grip_score', 'total_score', 'rating' }
    """
    # 1. 计算 BMI
    bmi = weight / ((height / 100) ** 2)
    bmi_score = get_bmi_score(bmi)
    
    results = {
        'bmi': round(bmi, 1),
        'bmi_score': bmi_score,
        'body_fat_score': None,
        'grip_score': None,
        'total_score': None,
        'rating': None,
        'missing_items': []
    }
    
    # 2. 体脂率（如果没有数据则跳过）
    if body_fat is not None:
        results['body_fat_score'] = get_body_fat_score(gender, age, body_fat)
    
    # 3. 握力（如果没有数据则跳过）
    if grip is not None:
        results['grip_score'] = get_grip_score(gender, age, grip)
    
    # 4. 计算综合得分（权重：BMI 5%，体脂率 10%，握力 10%）
    scores = []
    weights = []
    
    if bmi_score is not None:
        scores.append(bmi_score)
        weights.append(0.05)
    
    if results['body_fat_score'] is not None:
        scores.append(results['body_fat_score'])
        weights.append(0.10)
    
    if results['grip_score'] is not None:
        scores.append(results['grip_score'])
        weights.append(0.10)
    
    if scores:
        # 重新归一化权重
        total_weight = sum(weights)
        normalized_weights = [w / total_weight for w in weights]
        results['total_score'] = sum(s * w for s, w in zip(scores, normalized_weights))
        results['rating'] = get_physique_rating(results['total_score'])
    else:
        results['missing_items'] = ['bmi', 'body_fat', 'grip']
    
    return results
