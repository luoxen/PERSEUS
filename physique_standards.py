"""
国民体质测定标准（2023年版）核心评分模块
支持：成年人（20-59岁）、老年人（60-79岁）、幼儿（3-6岁）
"""

# ==================== 通用工具函数 ====================

def get_age_group(age, category='adult'):
    """根据年龄段返回对应的组别 key"""
    if category == 'adult' or category == 'elderly':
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
        elif 60 <= age <= 64:
            return (60, 64)
        elif 65 <= age <= 69:
            return (65, 69)
        elif 70 <= age <= 74:
            return (70, 74)
        elif 75 <= age <= 79:
            return (75, 79)
    return None

def get_elderly_age_group(age):
    """老年人年龄分组（60-79岁，5岁一组）"""
    if 60 <= age <= 64:
        return (60, 64)
    elif 65 <= age <= 69:
        return (65, 69)
    elif 70 <= age <= 74:
        return (70, 74)
    elif 75 <= age <= 79:
        return (75, 79)
    return None

def get_children_age_group(age):
    """幼儿年龄分组（3-6岁）"""
    # 3-5岁每0.5岁一组，6岁一组
    # 简化处理：按整数年龄分组
    if 3 <= age <= 3:
        return 3
    elif 4 <= age <= 4:
        return 4
    elif 5 <= age <= 5:
        return 5
    elif 6 <= age <= 6:
        return 6
    return None

def get_children_age_key(age):
    """获取幼儿年龄精确分组（用于评分表查找）"""
    # 3-5岁每0.5岁一组，6岁一组
    # 返回格式：'3.0', '3.5', '4.0', '4.5', '5.0', '5.5', '6.0'
    if 3 <= age < 3.5:
        return '3.0'
    elif 3.5 <= age < 4.0:
        return '3.5'
    elif 4.0 <= age < 4.5:
        return '4.0'
    elif 4.5 <= age < 5.0:
        return '4.5'
    elif 5.0 <= age < 5.5:
        return '5.0'
    elif 5.5 <= age < 6.0:
        return '5.5'
    elif 6.0 <= age < 7.0:
        return '6.0'
    return None


# ==================== 成年人 BMI 评分 ====================
def get_bmi_score(bmi):
    """成年人 BMI 评分（20-59岁通用）"""
    if bmi < 18.5:
        return 60
    elif 18.5 <= bmi < 24.0:
        return 100
    elif 24.0 <= bmi < 28.0:
        return 60
    else:
        return 20


# ==================== 老年人 BMI 评分 ====================
def get_elderly_bmi_score(bmi):
    """老年人 BMI 评分（60-79岁）"""
    if bmi < 18.5:
        return 40
    elif 18.5 <= bmi < 24.0:
        return 100
    elif 24.0 <= bmi < 28.0:
        return 60
    else:
        return 20


# ==================== 幼儿 BMI 评分 ====================
def get_children_bmi_score(bmi, age_key):
    """幼儿 BMI 评分（3-6岁）"""
    # BMI评分标准：60分(偏瘦) | 100分(正常) | 60分(超重) | 20分(肥胖)
    # 根据年龄查询对应的阈值
    bmi_standards = {
        '3.0': {'normal_low': 13.4, 'normal_high': 18.4, 'overweight': 20.0},
        '3.5': {'normal_low': 13.3, 'normal_high': 18.3, 'overweight': 19.9},
        '4.0': {'normal_low': 13.2, 'normal_high': 18.2, 'overweight': 19.9},
        '4.5': {'normal_low': 13.1, 'normal_high': 18.2, 'overweight': 19.9},
        '5.0': {'normal_low': 13.0, 'normal_high': 18.2, 'overweight': 19.9},
        '5.5': {'normal_low': 12.9, 'normal_high': 18.2, 'overweight': 20.1},
        '6.0': {'normal_low': 13.4, 'normal_high': 16.3, 'overweight': 17.6},
    }
    
    if age_key not in bmi_standards:
        return None
    
    std = bmi_standards[age_key]
    if bmi < std['normal_low']:
        return 60  # 偏瘦
    elif std['normal_low'] <= bmi < std['normal_high']:
        return 100  # 正常
    elif std['normal_high'] <= bmi < std['overweight']:
        return 60  # 超重
    else:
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

# 老年人（60-79岁）体脂率
BODY_FAT_ELDERLY_MALE = {
    (60, 64): (13.1, 23.0, 29.2),
    (65, 69): (13.0, 22.7, 29.2),
    (70, 74): (12.9, 22.5, 29.3),
    (75, 79): (12.3, 22.3, 29.5),
}

BODY_FAT_ELDERLY_FEMALE = {
    (60, 64): (23.2, 32.4, 37.7),
    (65, 69): (23.3, 32.8, 38.0),
    (70, 74): (22.4, 33.0, 38.4),
    (75, 79): (21.3, 32.7, 38.3),
}

def get_body_fat_score(gender, age, body_fat, category='adult'):
    """体脂率评分"""
    if category == 'elderly':
        age_group = get_elderly_age_group(age)
        if age_group is None:
            return None
        if gender == '男':
            low, normal, high = BODY_FAT_ELDERLY_MALE[age_group]
        else:
            low, normal, high = BODY_FAT_ELDERLY_FEMALE[age_group]
    else:
        age_group = get_age_group(age)
        if age_group is None:
            return None
        if gender == '男':
            low, normal, high = BODY_FAT_MALE[age_group]
        else:
            low, normal, high = BODY_FAT_FEMALE[age_group]
    
    if body_fat < low:
        return 60
    elif low <= body_fat <= normal:
        return 100
    elif normal < body_fat <= high:
        return 60
    else:
        return 20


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

# 老年人（60-79岁）握力
GRIP_ELDERLY_MALE = {
    (60, 64): [22.8, 24.5, 29.1, 31.8, 33.9, 35.8, 37.6, 39.5, 41.6, 44.3, 46.1, 48.9],
    (65, 69): [20.8, 22.5, 27.2, 30.0, 32.1, 34.0, 35.9, 37.8, 39.9, 42.7, 44.5, 47.4],
    (70, 74): [18.3, 20.0, 24.5, 27.2, 29.3, 31.2, 33.0, 35.0, 37.1, 39.9, 41.8, 44.7],
    (75, 79): [16.0, 17.5, 21.9, 24.6, 26.7, 28.6, 30.5, 32.4, 34.6, 37.5, 39.4, 42.4],
}

GRIP_ELDERLY_FEMALE = {
    (60, 64): [14.5, 15.5, 18.5, 20.3, 21.7, 22.9, 24.0, 25.3, 26.7, 28.6, 30.0, 32.2],
    (65, 69): [13.4, 14.5, 17.6, 19.4, 20.8, 22.0, 23.2, 24.4, 25.9, 27.8, 29.2, 31.4],
    (70, 74): [12.2, 13.3, 16.3, 18.1, 19.5, 20.7, 21.9, 23.2, 24.6, 26.6, 28.0, 30.4],
    (75, 79): [11.5, 12.5, 15.6, 17.4, 18.8, 20.0, 21.2, 22.5, 24.1, 26.2, 27.7, 30.3],
}

def get_grip_score(gender, age, grip, category='adult'):
    """握力评分（返回10-100分）"""
    if category == 'elderly':
        age_group = get_elderly_age_group(age)
        if age_group is None:
            return None
        if gender == '男':
            thresholds = GRIP_ELDERLY_MALE[age_group]
        else:
            thresholds = GRIP_ELDERLY_FEMALE[age_group]
    else:
        age_group = get_age_group(age)
        if age_group is None:
            return None
        if gender == '男':
            thresholds = GRIP_MALE[age_group]
        else:
            thresholds = GRIP_FEMALE[age_group]
    
    scores = [10, 30, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95, 100]
    for i, threshold in enumerate(thresholds):
        if grip < threshold:
            return scores[i]
    return 100


# ==================== 幼儿握力评分 ====================
GRIP_CHILDREN_MALE = {
    '3.0': [1.5, 1.6, 1.7, 2.2, 2.5, 2.9, 3.2, 3.6, 4.0, 4.6, 5.3, 5.9],
    '3.5': [1.6, 1.7, 1.8, 2.4, 2.9, 3.3, 3.7, 4.1, 4.5, 5.1, 5.8, 6.4],
    '4.0': [1.9, 2.0, 2.1, 2.9, 3.4, 3.9, 4.4, 4.8, 5.3, 5.9, 6.8, 7.4],
    '4.5': [2.0, 2.2, 2.3, 3.2, 3.8, 4.3, 4.8, 5.3, 5.8, 6.5, 7.3, 7.9],
    '5.0': [2.2, 2.5, 2.6, 3.6, 4.3, 4.9, 5.5, 6.0, 6.6, 7.3, 8.2, 8.9],
    '5.5': [2.4, 2.7, 2.8, 3.9, 4.7, 5.4, 5.9, 6.5, 7.1, 7.9, 8.8, 9.4],
    '6.0': [2.8, 3.2, 3.3, 4.5, 5.5, 6.1, 6.8, 7.4, 8.0, 8.8, 9.8, 10.5],
}

GRIP_CHILDREN_FEMALE = {
    '3.0': [1.6, 1.7, 1.8, 2.4, 2.8, 3.1, 3.5, 3.9, 4.5, 5.2, 5.9, 6.9],
    '3.5': [1.8, 2.0, 2.1, 2.8, 3.2, 3.7, 4.0, 4.4, 5.0, 5.7, 6.4, 7.3],
    '4.0': [2.1, 2.3, 2.4, 3.3, 3.8, 4.3, 4.7, 5.2, 5.8, 6.7, 7.4, 8.4],
    '4.5': [2.4, 2.7, 2.8, 3.7, 4.2, 4.7, 5.2, 5.7, 6.4, 7.2, 7.9, 8.8],
    '5.0': [2.7, 3.0, 3.1, 4.2, 4.8, 5.4, 5.9, 6.5, 7.2, 8.1, 8.8, 9.8],
    '5.5': [2.9, 3.4, 3.5, 4.8, 5.3, 5.8, 6.4, 7.0, 7.8, 8.7, 9.3, 10.4],
    '6.0': [3.2, 3.7, 3.8, 5.4, 6.0, 6.7, 7.3, 7.9, 8.7, 9.7, 10.4, 11.7],
}

def get_children_grip_score(gender, age_key, grip):
    """幼儿握力评分"""
    if gender == '男':
        thresholds = GRIP_CHILDREN_MALE.get(age_key)
    else:
        thresholds = GRIP_CHILDREN_FEMALE.get(age_key)
    
    if thresholds is None:
        return None
    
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


# ==================== 体质评估主函数 ====================
def evaluate_physique(gender, age, height, weight, body_fat=None, grip=None, category='adult'):
    """
    体质评估主函数
    参数：
        gender: '男' 或 '女'
        age: 年龄
        height: 身高(cm)
        weight: 体重(kg)
        body_fat: 体脂率(%)，可选
        grip: 握力(kg)，可选
        category: 'adult'(成年人), 'elderly'(老年人), 'children'(幼儿)
    返回：
        dict: {'bmi', 'bmi_score', 'body_fat_score', 'grip_score', 'total_score', 'rating', 'missing_items'}
    """
    # 计算 BMI
    bmi = weight / ((height / 100) ** 2)
    
    results = {
        'bmi': round(bmi, 1),
        'bmi_score': None,
        'body_fat_score': None,
        'grip_score': None,
        'total_score': None,
        'rating': None,
        'missing_items': [],
        'category': category
    }
    
    # 1. BMI 评分
    if category == 'adult':
        results['bmi_score'] = get_bmi_score(bmi)
    elif category == 'elderly':
        results['bmi_score'] = get_elderly_bmi_score(bmi)
    elif category == 'children':
        age_key = get_children_age_key(age)
        if age_key:
            results['bmi_score'] = get_children_bmi_score(bmi, age_key)
        else:
            results['missing_items'].append('bmi')
    
    # 2. 体脂率评分
    if body_fat is not None:
        if category == 'children':
            # 幼儿暂不支持体脂率评分
            pass
        else:
            results['body_fat_score'] = get_body_fat_score(gender, age, body_fat, category)
    
    # 3. 握力评分
    if grip is not None:
        if category == 'children':
            age_key = get_children_age_key(age)
            if age_key:
                results['grip_score'] = get_children_grip_score(gender, age_key, grip)
        else:
            results['grip_score'] = get_grip_score(gender, age, grip, category)
    
    # 4. 计算综合得分
    scores = []
    weights = []
    
    if results['bmi_score'] is not None:
        scores.append(results['bmi_score'])
        weights.append(0.05)
    
    if results['body_fat_score'] is not None:
        scores.append(results['body_fat_score'])
        weights.append(0.10)
    
    if results['grip_score'] is not None:
        scores.append(results['grip_score'])
        weights.append(0.10)
    
    if scores:
        total_weight = sum(weights)
        normalized_weights = [w / total_weight for w in weights]
        results['total_score'] = sum(s * w for s, w in zip(scores, normalized_weights))
        results['rating'] = get_physique_rating(results['total_score'])
    else:
        results['missing_items'] = ['bmi', 'body_fat', 'grip']
    
    return results
