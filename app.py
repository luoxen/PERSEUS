import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime
import os
import io
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, cm
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

# 导入体质测定和预测模块
import physique_standards as ps

# 页面配置
st.set_page_config(
    page_title="PERSEUS 个性化健康管理系统",
    page_icon="🏥",
    layout="wide"
)

# 自定义CSS
st.markdown("""
<style>
    .main-header { font-size: 2.5rem; color: #1f77b4; text-align: center; margin-bottom: 1rem; }
    .section-header { font-size: 1.3rem; color: #2c3e50; margin-top: 1rem; margin-bottom: 0.5rem; padding: 0.5rem; background-color: #f0f2f6; border-radius: 5px; }
    .product-card { background-color: white; padding: 1rem; border-radius: 10px; border: 1px solid #ddd; margin: 0.5rem 0; }
    .food-table { width: 100%; border-collapse: collapse; }
    .food-table td { padding: 8px; border: 1px solid #ddd; }
    .benefit-item { color: #28a745; }
</style>
""", unsafe_allow_html=True)

# 初始化session状态
if 'user_data' not in st.session_state:
    st.session_state.user_data = {}
if 'cgm_data' not in st.session_state:
    st.session_state.cgm_data = None
if 'report_generated' not in st.session_state:
    st.session_state.report_generated = False
if 'prediction_result' not in st.session_state:
    st.session_state.prediction_result = None


# ============ 注册中文字体（使用ReportLab内置CID字体） ============
def register_chinese_fonts():
    """
    注册中文字体
    使用 ReportLab 内置的 CID 中文字体 (STSong-Light)
    该字体无需系统字体文件支持，跨平台兼容
    """
    try:
        from reportlab.pdfbase.cidfonts import UnicodeCIDFont
        # 注册 CID 字体，支持中文
        pdfmetrics.registerFont(UnicodeCIDFont('STSong-Light'))
        return 'STSong-Light'
    except Exception as e:
        # 如果注册失败，回退到默认字体
        return 'Helvetica'

CHINESE_FONT = register_chinese_fonts()


# ============ 运动处方生成（含每个运动的好处）============
def generate_exercise_prescription(user_data, cgm_row=None):
    """生成详细运动处方，包含每个运动的好处"""
    exercise_level = user_data.get('exercise', '')
    hypo_time = cgm_row['cgm_hypo_time'] if cgm_row is not None else 0
    hyper_time = cgm_row['cgm_hyper_time'] if cgm_row is not None else 0
    
    # 运动好处说明
    benefits = {
        '快走': '🏃 提高心肺功能，消耗热量，稳定血糖，增强下肢力量',
        '慢跑': '🏃 改善心血管健康，促进脂肪燃烧，提高胰岛素敏感性',
        '深蹲': '💪 增强下肢力量和核心稳定性，提高基础代谢率',
        '俯卧撑': '💪 增强上肢力量和胸肌，改善体态',
        '平板支撑': '💪 强化核心肌群，改善腰背健康',
        '靠墙静蹲': '💪 增强大腿力量，保护膝关节，提高耐力',
        '手臂前平举': '💪 增强肩部力量，改善上肢线条',
        '坐姿抬腿': '💪 增强髋部力量，改善下肢血液循环',
        '引体向上': '💪 增强背部和手臂力量，改善体态',
        '波比跳': '🔥 全身性运动，高效燃脂，提高心肺功能',
        '弹力带划船': '💪 增强背部力量，改善圆肩驼背',
        '骑行': '🚴 有氧运动，保护膝关节，增强心肺功能',
        '游泳': '🏊 全身运动，关节压力小，改善心肺功能',
        '瑜伽': '🧘 提高柔韧性，缓解压力，改善身体平衡',
        '太极': '☯️ 改善平衡能力，放松身心，适合中老年人'
    }
    
    prescription = {
        'type': [],
        'frequency': '',
        'duration': '',
        'intensity': '',
        'warmup': [],
        'main_exercises': [],
        'cooldown': [],
        'precautions': [],
        'weekly_schedule': [],
        'exercise_benefits': []
    }
    
    # 确定强度
    if hypo_time > 20:
        intensity = "低强度（心率维持在最大心率的50-60%）"
        intensity_desc = "适合低血糖风险人群，安全第一"
    elif hyper_time > 30:
        intensity = "中等强度（心率维持在最大心率的60-75%）"
        intensity_desc = "适合高血糖人群，有效降低血糖"
    else:
        intensity = "中等-高强度（心率维持在最大心率的65-85%）"
        intensity_desc = "适合血糖稳定人群，全面提升体能"
    
    if exercise_level == "很少运动 (每周<1次)":
        prescription['type'] = ["有氧运动", "基础力量训练"]
        prescription['frequency'] = "每周3次（隔天进行）"
        prescription['duration'] = "每次20-30分钟"
        prescription['intensity'] = f"{intensity}（{intensity_desc}）"
        
        prescription['warmup'] = [
            {'name': '肩部环绕', 'duration': '1分钟', 'benefit': '激活肩关节，预防受伤'},
            {'name': '腰部扭转', 'duration': '1分钟', 'benefit': '活动脊柱，改善柔韧性'},
            {'name': '原地踏步', 'duration': '2分钟', 'benefit': '提高心率，预热身体'}
        ]
        
        prescription['main_exercises'] = [
            {'name': '快走', 'sets': '10-15分钟', 'benefit': benefits['快走']},
            {'name': '靠墙静蹲', 'sets': '3组×30秒', 'benefit': benefits['靠墙静蹲']},
            {'name': '手臂前平举', 'sets': '3组×15次', 'benefit': benefits['手臂前平举']},
            {'name': '坐姿抬腿', 'sets': '3组×15次', 'benefit': benefits['坐姿抬腿']}
        ]
        
        prescription['cooldown'] = [
            {'name': '大腿前侧拉伸', 'duration': '30秒/侧', 'benefit': '放松股四头肌，减少肌肉酸痛'},
            {'name': '小腿拉伸', 'duration': '30秒/侧', 'benefit': '预防小腿抽筋，改善柔韧性'},
            {'name': '深呼吸放松', 'duration': '2分钟', 'benefit': '降低心率，促进恢复'}
        ]
        
        prescription['weekly_schedule'] = [
            '周一: 快走15分钟 + 靠墙静蹲3组 + 手臂前平举3组',
            '周三: 快走15分钟 + 靠墙静蹲3组 + 坐姿抬腿3组',
            '周五: 快走15分钟 + 手臂前平举3组 + 坐姿抬腿3组'
        ]
        
        prescription['precautions'] = [
            '⚠️ 循序渐进，不要追求一次性完成所有动作',
            '⚠️ 运动前适当饮水，运动中少量多次补水',
            '⚠️ 如有不适，立即停止并休息',
            '⚠️ 建议在平坦路面或健身房进行'
        ]
        
    elif exercise_level == "偶尔运动 (每周1-2次)":
        prescription['type'] = ["有氧运动", "力量训练", "柔韧性训练"]
        prescription['frequency'] = "每周4次"
        prescription['duration'] = "每次30-40分钟"
        prescription['intensity'] = f"{intensity}（{intensity_desc}）"
        
        prescription['warmup'] = [
            {'name': '动态拉伸', 'duration': '3分钟', 'benefit': '提高关节灵活性，预防运动损伤'},
            {'name': '原地踏步', 'duration': '2分钟', 'benefit': '提高心率，为运动做准备'},
            {'name': '手臂摆动', 'duration': '1分钟', 'benefit': '激活肩部和上肢肌肉'}
        ]
        
        prescription['main_exercises'] = [
            {'name': '快走或慢跑', 'sets': '15-20分钟', 'benefit': benefits['快走']},
            {'name': '深蹲', 'sets': '3组×15次', 'benefit': benefits['深蹲']},
            {'name': '俯卧撑（跪姿）', 'sets': '3组×10次', 'benefit': benefits['俯卧撑']},
            {'name': '平板支撑', 'sets': '3组×30秒', 'benefit': benefits['平板支撑']},
            {'name': '弹力带划船', 'sets': '3组×15次', 'benefit': benefits['弹力带划船']}
        ]
        
        prescription['cooldown'] = [
            {'name': '全身静态拉伸', 'duration': '5分钟', 'benefit': '减少肌肉酸痛，促进恢复'},
            {'name': '深呼吸放松', 'duration': '2分钟', 'benefit': '降低心率，放松身心'}
        ]
        
        prescription['weekly_schedule'] = [
            '周一: 快走20分钟 + 深蹲3组 + 俯卧撑3组',
            '周三: 慢跑20分钟 + 平板支撑3组 + 弹力带划船3组',
            '周五: 快走20分钟 + 深蹲3组 + 俯卧撑3组',
            '周末: 户外活动（徒步、骑行）30分钟'
        ]
        
        prescription['precautions'] = [
            '⚠️ 运动前充分热身，避免肌肉拉伤',
            '⚠️ 注意补水，每15分钟饮水100-150ml',
            '⚠️ 穿着合适的运动鞋和运动服',
            '⚠️ 如有膝关节不适，深蹲改为靠墙静蹲'
        ]
        
    else:  # 经常运动或规律运动
        prescription['type'] = ["有氧运动", "力量训练", "高强度间歇训练", "柔韧性训练"]
        prescription['frequency'] = "每周5-6次"
        prescription['duration'] = "每次45-60分钟"
        prescription['intensity'] = f"{intensity}（{intensity_desc}）"
        
        prescription['warmup'] = [
            {'name': '动态拉伸', 'duration': '5分钟', 'benefit': '全面激活身体，预防运动损伤'},
            {'name': '轻度有氧热身', 'duration': '5分钟', 'benefit': '提高心率，增加肌肉血流量'},
            {'name': '关节活动', 'duration': '2分钟', 'benefit': '激活各关节，提高灵活性'}
        ]
        
        prescription['main_exercises'] = [
            {'name': '跑步或骑行', 'sets': '20-30分钟', 'benefit': benefits['骑行']},
            {'name': '深蹲', 'sets': '4组×20次', 'benefit': benefits['深蹲']},
            {'name': '俯卧撑', 'sets': '4组×15次', 'benefit': benefits['俯卧撑']},
            {'name': '引体向上（辅助）', 'sets': '4组×10次', 'benefit': benefits['引体向上']},
            {'name': '平板支撑', 'sets': '4组×45秒', 'benefit': benefits['平板支撑']},
            {'name': '波比跳', 'sets': '4组×12次', 'benefit': benefits['波比跳']}
        ]
        
        prescription['cooldown'] = [
            {'name': '静态拉伸', 'duration': '5-10分钟', 'benefit': '全面放松肌肉，促进恢复'},
            {'name': '泡沫轴放松', 'duration': '5分钟', 'benefit': '缓解肌肉紧张，促进血液循环'}
        ]
        
        prescription['weekly_schedule'] = [
            '周一: 跑步30分钟 + 深蹲4组 + 俯卧撑4组',
            '周二: 高强度间歇训练20分钟 + 柔韧性训练',
            '周三: 骑行30分钟 + 引体向上4组 + 平板支撑4组',
            '周四: 休息或低强度活动（散步、瑜伽）',
            '周五: 跑步30分钟 + 深蹲4组 + 波比跳4组',
            '周六: 高强度间歇训练20分钟 + 拉伸放松',
            '周日: 积极休息（散步、瑜伽、太极）'
        ]
        
        prescription['precautions'] = [
            '⚠️ 运动前后充分热身和放松，时间不少于10分钟',
            '⚠️ 注意身体信号：头晕、心悸、过度出汗需立即停止',
            '⚠️ 高强度训练后注意补充碳水化合物和蛋白质（运动后30分钟内）',
            '⚠️ 保证充分休息，每周至少1天完全休息'
        ]
    
    return prescription


# ============ 营养处方生成（含详细食品推荐）============
def generate_nutrition_prescription(user_data, cgm_row=None):
    """生成详细营养处方，包含早中晚吃什么、吃多少"""
    age = user_data.get('age', 35)
    height = user_data.get('height', 170)
    weight = user_data.get('weight', 70)
    gender = user_data.get('gender', '男')
    hypo_time = cgm_row['cgm_hypo_time'] if cgm_row is not None else 0
    hyper_time = cgm_row['cgm_hyper_time'] if cgm_row is not None else 0
    tir = cgm_row['cgm_TIR'] if cgm_row is not None else 80
    
    # 计算BMR
    if gender == '男':
        bmr = 10 * weight + 6.25 * height - 5 * age + 5
    else:
        bmr = 10 * weight + 6.25 * height - 5 * age - 161
    
    # 活动系数
    exercise_level = user_data.get('exercise', '')
    if exercise_level == "很少运动 (每周<1次)":
        activity_factor = 1.2
    elif exercise_level == "偶尔运动 (每周1-2次)":
        activity_factor = 1.375
    elif exercise_level == "经常运动 (每周3-4次)":
        activity_factor = 1.55
    else:
        activity_factor = 1.725
    
    tdee = bmr * activity_factor
    
    # 根据血糖状态调整
    if hypo_time > 20:
        calorie_adjustment = 300
        carbs_ratio = 0.55
        protein_ratio = 0.25
        fat_ratio = 0.20
        meal_plan_type = "6餐/天（防止低血糖）"
        special_note = "⚠️ 重点: 增加餐次，每餐保证15-30g复合碳水化合物"
        carb_g_per_meal = "30-45g"
        food_emphasis = "复合碳水化合物和蛋白质"
    elif hyper_time > 30:
        calorie_adjustment = -200
        carbs_ratio = 0.40
        protein_ratio = 0.30
        fat_ratio = 0.30
        meal_plan_type = "3餐/天（控制总量）"
        special_note = "⚠️ 重点: 严格控制碳水化合物，选择低GI食物"
        carb_g_per_meal = "20-35g"
        food_emphasis = "低GI食物和高蛋白"
    else:
        calorie_adjustment = 0
        carbs_ratio = 0.50
        protein_ratio = 0.25
        fat_ratio = 0.25
        meal_plan_type = "3-4餐/天"
        special_note = "✅ 重点: 均衡饮食，维持健康状态"
        carb_g_per_meal = "40-60g"
        food_emphasis = "均衡营养"
    
    daily_calories = tdee + calorie_adjustment
    
    # 宏量营养素
    carbs_g = (daily_calories * carbs_ratio) / 4
    protein_g = (daily_calories * protein_ratio) / 4
    fat_g = (daily_calories * fat_ratio) / 9
    
    # ============ 详细餐食推荐 ============
    meals = {
        '早餐 (7:00-8:00)': {
            'calories': int(daily_calories * 0.25),
            'carbs': f"{int(carbs_g * 0.25)}g",
            'protein': f"{int(protein_g * 0.25)}g",
            'fat': f"{int(fat_g * 0.25)}g",
            'options': [
                {'food': '全麦面包', 'amount': '2片 (约60g)', 'calories': '160', 'note': '富含膳食纤维，稳定血糖'},
                {'food': '鸡蛋', 'amount': '2个 (约100g)', 'calories': '140', 'note': '优质蛋白，增加饱腹感'},
                {'food': '牛奶', 'amount': '200ml', 'calories': '120', 'note': '补充钙质和蛋白质'},
                {'food': '燕麦粥', 'amount': '50g', 'calories': '190', 'note': '低GI食物，提供持久能量'},
                {'food': '坚果', 'amount': '30g', 'calories': '180', 'note': '健康脂肪，稳定血糖'},
                {'food': '水果', 'amount': '1份 (约150g)', 'calories': '80', 'note': '提供维生素和膳食纤维'}
            ],
            'sample_meals': [
                '🥣 燕麦粥50g + 牛奶200ml + 鸡蛋1个 + 水果1份',
                '🍞 全麦面包2片 + 鸡蛋2个 + 牛奶200ml',
                '🥣 杂粮粥 + 豆腐脑 + 小菜'
            ]
        },
        '加餐 (10:00)': {
            'calories': int(daily_calories * 0.10) if hypo_time > 20 else 0,
            'carbs': "15g" if hypo_time > 20 else "可选",
            'protein': "5g" if hypo_time > 20 else "可选",
            'fat': "5g" if hypo_time > 20 else "可选",
            'options': [
                {'food': '苹果', 'amount': '1个 (约150g)', 'calories': '80', 'note': '低GI水果，提供能量'},
                {'food': '全麦饼干', 'amount': '3片', 'calories': '90', 'note': '快速补充碳水'},
                {'food': '坚果', 'amount': '30g', 'calories': '180', 'note': '健康脂肪，稳定血糖'},
                {'food': '酸奶', 'amount': '150ml', 'calories': '100', 'note': '益生菌，促进消化'}
            ] if hypo_time > 20 else [],
            'sample_meals': [
                '🍎 苹果1个 + 坚果15g',
                '🥛 酸奶150ml + 全麦饼干2片'
            ] if hypo_time > 20 else ['💡 血糖正常时可选择不加餐，或根据饥饿感决定']
        },
        '午餐 (12:00-13:00)': {
            'calories': int(daily_calories * 0.35),
            'carbs': f"{int(carbs_g * 0.35)}g",
            'protein': f"{int(protein_g * 0.35)}g",
            'fat': f"{int(fat_g * 0.35)}g",
            'options': [
                {'food': '糙米饭', 'amount': '150g (约1碗)', 'calories': '180', 'note': '低GI主食，持续供能'},
                {'food': '鸡胸肉', 'amount': '150g', 'calories': '165', 'note': '高蛋白低脂肪，增加饱腹感'},
                {'food': '鱼类', 'amount': '150g', 'calories': '180', 'note': '富含omega-3，有益心血管'},
                {'food': '豆腐', 'amount': '150g', 'calories': '120', 'note': '植物蛋白，降低胆固醇'},
                {'food': '绿叶蔬菜', 'amount': '200g', 'calories': '60', 'note': '富含膳食纤维和维生素'},
                {'food': '荞麦面', 'amount': '100g', 'calories': '160', 'note': '低GI主食，适合控糖'}
            ],
            'sample_meals': [
                '🍚 糙米饭150g + 鸡胸肉150g + 西兰花200g',
                '🍜 荞麦面100g + 三文鱼150g + 蔬菜沙拉',
                '🥗 全麦三明治 + 蔬菜汤 + 水果'
            ]
        },
        '加餐 (15:30)': {
            'calories': int(daily_calories * 0.10) if hypo_time > 20 else 0,
            'carbs': "15g" if hypo_time > 20 else "可选",
            'protein': "5g" if hypo_time > 20 else "可选",
            'fat': "5g" if hypo_time > 20 else "可选",
            'options': [
                {'food': '香蕉', 'amount': '1根 (约120g)', 'calories': '100', 'note': '快速补充能量'},
                {'food': '酸奶', 'amount': '150ml', 'calories': '100', 'note': '补充蛋白质和钙质'},
                {'food': '全麦面包', 'amount': '1片', 'calories': '80', 'note': '提供持久能量'}
            ] if hypo_time > 20 else [],
            'sample_meals': [
                '🍌 香蕉1根',
                '🥛 酸奶150ml'
            ] if hypo_time > 20 else ['💡 可选择水果或坚果作为健康零食']
        },
        '晚餐 (18:00-19:00)': {
            'calories': int(daily_calories * 0.30),
            'carbs': f"{int(carbs_g * 0.30)}g",
            'protein': f"{int(protein_g * 0.30)}g",
            'fat': f"{int(fat_g * 0.30)}g",
            'options': [
                {'food': '红薯', 'amount': '200g (约1个)', 'calories': '180', 'note': '低GI主食，富含膳食纤维'},
                {'food': '三文鱼', 'amount': '150g', 'calories': '200', 'note': '富含omega-3，抗炎'},
                {'food': '鸡腿肉', 'amount': '150g', 'calories': '180', 'note': '优质蛋白，增加饱腹感'},
                {'food': '西蓝花', 'amount': '200g', 'calories': '55', 'note': '富含维生素C和膳食纤维'},
                {'food': '糙米饭', 'amount': '100g', 'calories': '120', 'note': '低GI主食'},
                {'food': '全麦意面', 'amount': '100g', 'calories': '160', 'note': '低GI主食'}
            ],
            'sample_meals': [
                '🍠 红薯200g + 三文鱼150g + 西蓝花200g',
                '🍚 糙米饭100g + 豆腐150g + 绿叶蔬菜',
                '🍝 全麦意面100g + 鸡肉150g + 番茄酱'
            ]
        }
    }
    
    # 如果低血糖风险高，添加睡前加餐
    if hypo_time > 20:
        meals['睡前加餐 (21:30)'] = {
            'calories': int(daily_calories * 0.10),
            'carbs': "20g",
            'protein': "10g",
            'fat': "5g",
            'options': [
                {'food': '牛奶', 'amount': '200ml', 'calories': '120', 'note': '含色氨酸，有助于睡眠'},
                {'food': '燕麦', 'amount': '20g', 'calories': '80', 'note': '慢速吸收碳水，稳定夜间血糖'},
                {'food': '全麦饼干', 'amount': '2片', 'calories': '60', 'note': '补充碳水'},
                {'food': '花生酱', 'amount': '1汤匙', 'calories': '100', 'note': '健康脂肪，稳定血糖'}
            ],
            'sample_meals': [
                '🥛 牛奶200ml + 燕麦20g',
                '🍪 全麦饼干2片 + 花生酱1汤匙'
            ]
        }
    
    return {
        'daily_calories': int(daily_calories),
        'bmr': int(bmr),
        'tdee': int(tdee),
        'carbs': {'grams': int(carbs_g), 'percentage': int(carbs_ratio * 100)},
        'protein': {'grams': int(protein_g), 'percentage': int(protein_ratio * 100)},
        'fat': {'grams': int(fat_g), 'percentage': int(fat_ratio * 100)},
        'meal_plan_type': meal_plan_type,
        'meal_schedule': meals,
        'special_note': special_note,
        'carb_g_per_meal': carb_g_per_meal,
        'food_emphasis': food_emphasis
    }


# ============ 产品推荐 ============
def generate_product_recommendations(user_data, cgm_row=None):
    """生成产品推荐"""
    products = []
    
    if cgm_row is None:
        products = [
            {'name': '智能血糖仪', 'description': '精准测量血糖，记录数据趋势', 'usage': '每周测量2-3次空腹和餐后血糖', 'priority': '💡 建议'},
            {'name': '膳食纤维补充剂', 'description': '促进肠道健康，平稳餐后血糖', 'usage': '餐前服用，每日1-2次', 'priority': '💡 建议'},
            {'name': '运动追踪手环', 'description': '记录步数、心率和睡眠质量', 'usage': '每日佩戴，设定运动目标', 'priority': '💡 建议'}
        ]
        return products
    
    hypo_time = cgm_row['cgm_hypo_time']
    hyper_time = cgm_row['cgm_hyper_time']
    
    if hypo_time > 15:
        products.append({'name': '快速升糖葡萄糖片', 'description': '每片含4g葡萄糖，快速提升血糖', 'usage': '低血糖时立即服用4片，15分钟后复测', 'priority': '🔥 必备'})
        products.append({'name': '低血糖急救包', 'description': '含葡萄糖凝胶、果汁、能量棒', 'usage': '随身携带，出现症状时使用', 'priority': '🔥 推荐'})
    
    if hyper_time > 20:
        products.append({'name': '低GI代餐粉', 'description': '低升糖指数，控制血糖波动', 'usage': '代替一餐或作为加餐', 'priority': '⭐ 推荐'})
    
    products.append({'name': '连续血糖监测仪 (CGM)', 'description': '实时监测血糖波动', 'usage': '佩戴7-14天获取完整数据', 'priority': '💡 建议'})
    products.append({'name': '膳食纤维补充剂', 'description': '促进肠道健康，平稳血糖', 'usage': '每日1-2次，餐前服用', 'priority': '💡 建议'})
    
    return products


# ============ PDF生成（支持中文） ============
def create_detailed_pdf(user_data, cgm_row, exercise_prescription, nutrition_prescription, products):
    """生成详细PDF报告（支持中文，无需系统字体）"""
    pdf_buffer = io.BytesIO()
    doc = SimpleDocTemplate(pdf_buffer, pagesize=A4,
                           rightMargin=1.5*cm, leftMargin=1.5*cm,
                           topMargin=1.5*cm, bottomMargin=1.5*cm)
    
    # ========== 在函数内部重新注册中文字体 ==========
    # 使用 ReportLab 内置的 CID 中文字体，无需系统字体文件
    try:
        from reportlab.pdfbase.cidfonts import UnicodeCIDFont
        pdfmetrics.registerFont(UnicodeCIDFont('STSong-Light'))
        chinese_font = 'STSong-Light'
    except Exception as e:
        # 如果注册失败，回退到默认字体
        chinese_font = 'Helvetica'
    
    styles = getSampleStyleSheet()
    
    # 定义使用中文字体的样式
    title_style = ParagraphStyle('CustomTitle', parent=styles['Heading1'],
                                 fontName=chinese_font, fontSize=22,
                                 textColor=colors.HexColor('#1f77b4'),
                                 alignment=TA_CENTER, spaceAfter=20)
    
    heading_style = ParagraphStyle('CustomHeading', parent=styles['Heading2'],
                                   fontName=chinese_font, fontSize=16,
                                   textColor=colors.HexColor('#2c3e50'),
                                   spaceAfter=10, spaceBefore=16)
    
    subheading_style = ParagraphStyle('CustomSubHeading', parent=styles['Heading3'],
                                      fontName=chinese_font, fontSize=13,
                                      textColor=colors.HexColor('#34495e'),
                                      spaceAfter=8, spaceBefore=12)
    
    body_style = ParagraphStyle('CustomBody', parent=styles['Normal'],
                                fontName=chinese_font, fontSize=10,
                                spaceAfter=4, leading=14)
    
    story = []
    
    # 标题
    story.append(Paragraph("PERSEUS 个性化健康评估报告", title_style))
    story.append(Spacer(1, 0.1*inch))
    
    # 用户信息
    story.append(Paragraph(f"姓名: {user_data.get('name', '未填写')} | 年龄: {user_data.get('age', '未填写')}岁 | 性别: {user_data.get('gender', '未填写')}", body_style))
    story.append(Paragraph(f"身高: {user_data.get('height', '未填写')}cm | 体重: {user_data.get('weight', '未填写')}kg", body_style))
    story.append(Paragraph(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", body_style))
    story.append(Spacer(1, 0.2*inch))
    
    # 1. 健康概览
    story.append(Paragraph("1. 健康概览", heading_style))
    story.append(Paragraph(f"糖尿病类型: {user_data.get('diabetes_type', '未填写')}", body_style))
    story.append(Paragraph(f"用药情况: {user_data.get('medication', '未填写')}", body_style))
    story.append(Paragraph(f"运动习惯: {user_data.get('exercise', '未填写')}", body_style))
    story.append(Paragraph(f"饮食习惯: {user_data.get('diet', '未填写')}", body_style))
    story.append(Paragraph(f"睡眠时长: {user_data.get('sleep', '未填写')} 小时/天", body_style))
    story.append(Paragraph(f"压力水平: {user_data.get('stress', '未填写')}", body_style))
    if user_data.get('height') and user_data.get('weight'):
        height_m = float(user_data['height']) / 100
        weight = float(user_data['weight'])
        bmi = weight / (height_m ** 2)
        bmi_status = "偏瘦" if bmi < 18.5 else "正常" if bmi < 24 else "超重" if bmi < 28 else "肥胖"
        story.append(Paragraph(f"BMI: {bmi:.1f} ({bmi_status})", body_style))
    story.append(Spacer(1, 0.15*inch))
    
    # 2. 血糖数据
    if cgm_row is not None:
        story.append(Paragraph("2. 血糖监测数据", heading_style))
        cgm_data = [
            ["指标", "数值", "评估"],
            ["TIR (目标范围时间)", f"{cgm_row['cgm_TIR']:.1f}%", "✅ 良好" if cgm_row['cgm_TIR'] >= 85 else "⚠️ 需改善"],
            ["平均血糖", f"{cgm_row['cgm_mean']:.1f} mg/dL", "正常" if 70 <= cgm_row['cgm_mean'] <= 140 else "异常"],
            ["高血糖时间", f"{cgm_row['cgm_hyper_time']:.1f}%", "⚠️ 偏高" if cgm_row['cgm_hyper_time'] > 15 else "✅ 正常"],
            ["低血糖时间", f"{cgm_row['cgm_hypo_time']:.1f}%", "⚠️ 偏高" if cgm_row['cgm_hypo_time'] > 5 else "✅ 正常"],
            ["血糖波动", f"{cgm_row['cgm_std']:.1f}", "✅ 稳定" if cgm_row['cgm_std'] < 30 else "⚠️ 波动大"]
        ]
        cgm_table = Table(cgm_data, colWidths=[3*cm, 3*cm, 3.5*cm])
        cgm_table.setStyle(TableStyle([
            ('FONT', (0, 0), (-1, -1), chinese_font),
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1f77b4')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            ('FONTSIZE', (0, 0), (-1, 0), 11),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
        ]))
        story.append(cgm_table)
        story.append(Spacer(1, 0.15*inch))
    else:
        story.append(Paragraph("2. 血糖监测数据", heading_style))
        story.append(Paragraph("⚠️ 未提供CGM数据，建议使用血糖仪定期监测", body_style))
        story.append(Spacer(1, 0.15*inch))
    
    # 3. 运动处方
    story.append(Paragraph("3. 运动处方", heading_style))
    story.append(Paragraph(f"运动类型: {', '.join(exercise_prescription['type'])}", body_style))
    story.append(Paragraph(f"频率: {exercise_prescription['frequency']}", body_style))
    story.append(Paragraph(f"时长: {exercise_prescription['duration']}", body_style))
    story.append(Paragraph(f"强度: {exercise_prescription['intensity']}", body_style))
    story.append(Spacer(1, 0.05*inch))
    
    story.append(Paragraph("热身活动:", subheading_style))
    for item in exercise_prescription['warmup']:
        story.append(Paragraph(f"• {item['name']} ({item['duration']}) - {item['benefit']}", body_style))
    
    story.append(Paragraph("主要训练 (含每项运动的好处):", subheading_style))
    for item in exercise_prescription['main_exercises']:
        story.append(Paragraph(f"• {item['name']}: {item['sets']}", body_style))
        story.append(Paragraph(f"  ✓ {item['benefit']}", body_style))
    
    story.append(Paragraph("放松活动:", subheading_style))
    for item in exercise_prescription['cooldown']:
        story.append(Paragraph(f"• {item['name']} ({item['duration']}) - {item['benefit']}", body_style))
    
    story.append(Paragraph("注意事项:", subheading_style))
    for item in exercise_prescription['precautions']:
        story.append(Paragraph(f"• {item}", body_style))
    
    story.append(Paragraph("每周训练计划:", subheading_style))
    for item in exercise_prescription['weekly_schedule']:
        story.append(Paragraph(f"• {item}", body_style))
    story.append(Spacer(1, 0.15*inch))
    
    # 4. 营养处方
    story.append(Paragraph("4. 营养处方", heading_style))
    story.append(Paragraph(f"每日推荐热量: {nutrition_prescription['daily_calories']} kcal", body_style))
    story.append(Paragraph(f"基础代谢率: {nutrition_prescription['bmr']} kcal", body_style))
    story.append(Paragraph(f"每日总消耗: {nutrition_prescription['tdee']} kcal", body_style))
    story.append(Spacer(1, 0.05*inch))
    
    story.append(Paragraph("宏量营养素:", subheading_style))
    story.append(Paragraph(f"碳水化合物: {nutrition_prescription['carbs']['grams']}g ({nutrition_prescription['carbs']['percentage']}%)", body_style))
    story.append(Paragraph(f"蛋白质: {nutrition_prescription['protein']['grams']}g ({nutrition_prescription['protein']['percentage']}%)", body_style))
    story.append(Paragraph(f"脂肪: {nutrition_prescription['fat']['grams']}g ({nutrition_prescription['fat']['percentage']}%)", body_style))
    story.append(Spacer(1, 0.05*inch))
    
    story.append(Paragraph(f"餐食计划: {nutrition_prescription['meal_plan_type']}", body_style))
    story.append(Spacer(1, 0.05*inch))
    
    story.append(Paragraph("详细餐食推荐:", subheading_style))
    for meal_name, meal_info in nutrition_prescription['meal_schedule'].items():
        if meal_info.get('calories', 0) > 0:
            story.append(Paragraph(f"{meal_name} (约{meal_info['calories']}kcal)", body_style))
        else:
            story.append(Paragraph(f"{meal_name}", body_style))
        story.append(Paragraph(f"  碳水: {meal_info['carbs']} | 蛋白质: {meal_info['protein']} | 脂肪: {meal_info['fat']}", body_style))
        if meal_info.get('options') and len(meal_info['options']) > 0:
            story.append(Paragraph("  食物选择:", body_style))
            for opt in meal_info['options']:
                story.append(Paragraph(f"    • {opt['food']} {opt['amount']} ({opt['calories']}kcal) - {opt['note']}", body_style))
        if meal_info.get('sample_meals'):
            story.append(Paragraph("  示例搭配:", body_style))
            for sample in meal_info['sample_meals']:
                story.append(Paragraph(f"    • {sample}", body_style))
        story.append(Spacer(1, 0.05*inch))
    
    story.append(Paragraph(f"特别提示: {nutrition_prescription['special_note']}", body_style))
    story.append(Paragraph(f"重点营养: {nutrition_prescription['food_emphasis']}", body_style))
    story.append(Spacer(1, 0.15*inch))
    
    # 5. 产品推荐
    story.append(Paragraph("5. 产品推荐", heading_style))
    for product in products:
        story.append(Paragraph(f"{product['priority']} {product['name']}", subheading_style))
        story.append(Paragraph(f"  说明: {product['description']}", body_style))
        story.append(Paragraph(f"  使用: {product['usage']}", body_style))
        story.append(Spacer(1, 0.05*inch))
    
    doc.build(story)
    pdf_buffer.seek(0)
    return pdf_buffer


# ============= 主界面 =============

st.markdown('<h1 class="main-header">🏥 PERSEUS 个性化健康管理系统</h1>', unsafe_allow_html=True)
st.markdown("---")

col_left, col_right = st.columns([1, 1.5])

with col_left:
    st.markdown('<div class="section-header">👤 个人信息</div>', unsafe_allow_html=True)
    
    with st.form("user_info_form"):
        name = st.text_input("姓名/昵称", placeholder="请输入您的姓名")
        age = st.number_input("年龄", min_value=1, max_value=120, value=35, step=1)
        gender = st.selectbox("性别", ["男", "女", "其他"])
        height = st.number_input("身高 (cm)", min_value=50, max_value=250, value=165, step=1)
        weight = st.number_input("体重 (kg)", min_value=20, max_value=300, value=70, step=1)
        
        st.markdown('<div class="section-header">🩺 健康状况</div>', unsafe_allow_html=True)
        
        diabetes_type = st.selectbox("糖尿病类型", ["1型糖尿病", "2型糖尿病", "妊娠期糖尿病", "其他", "暂不确定"])
        diagnosis_date = st.text_input("确诊时间", placeholder="例如: 2023年5月")
        medication = st.selectbox("用药情况", ["胰岛素治疗", "口服降糖药", "胰岛素+口服药", "生活方式干预", "其他"])
        complications = st.text_area("并发症 (如有)", placeholder="例如: 视网膜病变、肾病等，如无请留空")
        
        st.markdown('<div class="section-header">🏃 生活方式</div>', unsafe_allow_html=True)
        
        exercise = st.selectbox("运动习惯", ["很少运动 (每周<1次)", "偶尔运动 (每周1-2次)", "经常运动 (每周3-4次)", "规律运动 (每周5次以上)"])
        diet = st.selectbox("饮食习惯", ["普通饮食", "素食", "低碳水饮食", "高蛋白饮食", "其他"])
        sleep = st.number_input("每天睡眠时长 (小时)", min_value=1.0, max_value=24.0, value=7.0, step=0.5)
        stress = st.select_slider("压力水平", options=["很低", "较低", "中等", "较高", "很高"])
        
        st.markdown('<div class="section-header">📊 CGM数据 (可选)</div>', unsafe_allow_html=True)
        st.info("💡 上传CGM数据可获得更准确的血糖分析和个性化建议")
        uploaded_file = st.file_uploader("上传CGM数据CSV文件 (可选)", type=['csv'])
        use_example = st.checkbox("使用示例数据（仅用于演示）")
        
        submitted = st.form_submit_button("🚀 生成个性化报告", type="primary", use_container_width=True)

with col_right:
    if submitted:
        st.session_state.user_data = {
            'name': name or "未填写",
            'age': age,
            'gender': gender,
            'height': height,
            'weight': weight,
            'diabetes_type': diabetes_type,
            'diagnosis_date': diagnosis_date or "未填写",
            'medication': medication,
            'complications': complications or "无",
            'exercise': exercise,
            'diet': diet,
            'sleep': sleep,
            'stress': stress
        }
        
        cgm_row = None
        if uploaded_file is not None:
            try:
                df = pd.read_csv(uploaded_file)
                cgm_row = df.iloc[0]
                st.success("✅ CGM数据加载成功!")
            except Exception as e:
                st.error(f"❌ CGM数据加载失败: {str(e)}")
        elif use_example and os.path.exists("/Users/Admin/Documents/运动营养/PERSEUS/PERSEUS系统/output/cgm_analysis_with_levels.csv"):
            df = pd.read_csv("/Users/Admin/Documents/运动营养/PERSEUS/PERSEUS系统/output/cgm_analysis_with_levels.csv")
            cgm_row = df.iloc[0]
            st.info("📊 使用示例CGM数据")
        else:
            st.info("📋 未加载CGM数据，将基于您的个人信息生成报告")
        
        # ==================== 🚀 3个月血糖预测 ====================
        # 如果上传了CGM文件且数据量足够，自动触发预测
        if uploaded_file is not None:
            try:
                # 读取完整的CGM时间序列
                df_full = pd.read_csv(uploaded_file)
                # 检查是否有血糖列
                glucose_col = None
                for col in ['glucose', 'glucose_value', 'sensor_glucose', 'bg', '血糖']:
                    if col in df_full.columns:
                        glucose_col = col
                        break
                
                if glucose_col is not None:
                    cgm_series = df_full[glucose_col].dropna().values
                    if len(cgm_series) >= 30:
                        import perseus_predictor as pp
                        predictor = pp.PERSEUSPredictor()
                        predictor.train(cgm_data=cgm_series)
                        prediction_result = predictor.predict_3months()
                        st.session_state.prediction_result = prediction_result
                        st.success("✅ 3个月血糖预测已完成！")
                    else:
                        st.warning(f"⚠️ CGM数据不足30天（当前{len(cgm_series)}天），无法进行预测")
                else:
                    st.info("📋 未找到血糖数据列，跳过预测")
            except Exception as e:
                st.warning(f"⚠️ 预测功能暂不可用: {str(e)}")
        # ==================== 预测模块结束 ====================
        
        st.session_state.report_generated = True
        st.session_state.cgm_row = cgm_row
        st.rerun()


# ==================== 🏃 体质测定模块（全年龄段） ====================
st.markdown("---")
st.markdown('<div class="section-header">🏃 国民体质测定（全年龄段）</div>', unsafe_allow_html=True)

with st.expander("📋 填写体质测试数据，评估您的体质等级（可选）", expanded=False):
    st.info("💡 根据《国民体质测定标准》（2023年版），覆盖幼儿（3-6岁）、成年人（20-59岁）、老年人（60-79岁）")
    st.caption("📌 评估结果仅供参考，不作为医疗诊断依据")
    
    # 年龄段选择
    age_category = st.radio(
        "选择年龄段",
        ["成年人（20-59岁）", "老年人（60-79岁）", "幼儿（3-6岁）"],
        horizontal=True,
        key="phy_category"
    )
    
    col1, col2, col3 = st.columns(3)
    with col1:
        test_gender = st.selectbox("性别", ["男", "女"], key="phy_gender")
        
        # 根据年龄段设置年龄范围
        if age_category == "成年人（20-59岁）":
            test_age = st.number_input("年龄", min_value=20, max_value=59, value=30, key="phy_age")
            category_key = 'adult'
        elif age_category == "老年人（60-79岁）":
            test_age = st.number_input("年龄", min_value=60, max_value=79, value=65, key="phy_age")
            category_key = 'elderly'
        else:  # 幼儿
            test_age = st.number_input("年龄（3-6岁）", min_value=3, max_value=6, value=5, key="phy_age")
            category_key = 'children'
        
        test_height = st.number_input("身高（cm）", min_value=50, max_value=250, value=170, key="phy_height")
        test_weight = st.number_input("体重（kg）", min_value=10, max_value=200, value=70, key="phy_weight")
    
    with col2:
        if category_key != 'children':
            test_body_fat = st.number_input("体脂率（%，可选）", min_value=5.0, max_value=50.0, value=None, step=0.5, key="phy_fat")
        else:
            test_body_fat = None
            st.info("👶 幼儿暂不需要填写体脂率")
        
        test_grip = st.number_input("握力（kg，可选）", min_value=0.0, max_value=100.0, value=None, step=0.5, key="phy_grip")
    
    with col3:
        st.markdown("**📋 测试说明**")
        if category_key == 'adult':
            st.caption("• 成年人（20-59岁）")
            st.caption("• 体脂率、握力为可选项目")
        elif category_key == 'elderly':
            st.caption("• 老年人（60-79岁）")
            st.caption("• 体脂率、握力为可选项目")
        else:
            st.caption("• 幼儿（3-6岁）")
            st.caption("• 握力为可选项目")
        st.caption("• 填写越多，评估越准确")
    
    if st.button("🏃 开始体质评估", key="physique_btn"):
        # 年龄范围验证
        if category_key == 'adult' and (test_age < 20 or test_age > 59):
            st.warning("⚠️ 成年人年龄范围为20-59岁")
        elif category_key == 'elderly' and (test_age < 60 or test_age > 79):
            st.warning("⚠️ 老年人年龄范围为60-79岁")
        elif category_key == 'children' and (test_age < 3 or test_age > 6):
            st.warning("⚠️ 幼儿年龄范围为3-6岁")
        else:
            # 调用体质评估模块
            result = ps.evaluate_physique(
                gender=test_gender,
                age=test_age,
                height=test_height,
                weight=test_weight,
                body_fat=test_body_fat if test_body_fat else None,
                grip=test_grip if test_grip else None,
                category=category_key
            )
            
            # 显示结果
            st.markdown("---")
            st.subheader("📊 体质评估结果")
            
            # 显示年龄段
            category_names = {
                'adult': '成年人（20-59岁）',
                'elderly': '老年人（60-79岁）',
                'children': '幼儿（3-6岁）'
            }
            st.caption(f"📌 评估标准：{category_names.get(category_key, '')}")
            
            col_a, col_b, col_c = st.columns(3)
            with col_a:
                st.metric("BMI", f"{result['bmi']:.1f}", delta=f"{result['bmi_score']}分" if result['bmi_score'] else None)
            with col_b:
                if result['body_fat_score'] is not None:
                    st.metric("体脂率", f"{test_body_fat}%", delta=f"{result['body_fat_score']}分")
                else:
                    st.info("体脂率：未填写")
            with col_c:
                if result['grip_score'] is not None:
                    st.metric("握力", f"{test_grip}kg", delta=f"{result['grip_score']}分")
                else:
                    st.info("握力：未填写")
            
            if result['total_score'] is not None:
                st.success(f"🏆 综合得分：**{result['total_score']:.1f} 分**")
                
                rating = result['rating']
                rating_emoji = {
                    "一级（优秀）": "🟢",
                    "二级（良好）": "🔵",
                    "三级（合格）": "🟡",
                    "四级（不合格）": "🔴"
                }
                st.markdown(f"### {rating_emoji.get(rating, '')} {rating}")
                
                if "优秀" in rating:
                    st.success("🎉 优秀！继续保持良好的运动和生活习惯！")
                elif "良好" in rating:
                    st.info("👍 良好！针对较弱指标加强锻炼，争取达到优秀！")
                elif "合格" in rating:
                    st.warning("💪 合格！建议增加运动频率，改善饮食结构。")
                else:
                    st.error("⚠️ 需要改善！建议咨询专业教练或医生，制定针对性训练计划。")
            else:
                st.warning("⚠️ 数据不足，请至少填写身高和体重")


# ==================== 显示健康报告 ====================
if st.session_state.get('report_generated', False):
    user_data = st.session_state.user_data
    cgm_row = st.session_state.get('cgm_row')
    
    # 生成处方
    exercise_prescription = generate_exercise_prescription(user_data, cgm_row)
    nutrition_prescription = generate_nutrition_prescription(user_data, cgm_row)
    products = generate_product_recommendations(user_data, cgm_row)
    
    st.markdown("---")
    st.markdown('<h2 style="color:#1f77b4;">📋 个性化健康报告</h2>', unsafe_allow_html=True)
    
    # 用户信息摘要
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("姓名", user_data.get('name', '未填写'))
    with col2:
        st.metric("年龄", f"{user_data.get('age', '')} 岁")
    with col3:
        st.metric("身高/体重", f"{user_data.get('height', '')}/{user_data.get('weight', '')} cm/kg")
    with col4:
        if user_data.get('height') and user_data.get('weight'):
            height_m = float(user_data['height']) / 100
            weight = float(user_data['weight'])
            bmi = weight / (height_m ** 2)
            st.metric("BMI", f"{bmi:.1f}")
    
    # 血糖数据
    if cgm_row is not None:
        st.markdown('<div class="section-header">📊 血糖数据</div>', unsafe_allow_html=True)
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("TIR", f"{cgm_row['cgm_TIR']:.1f}%")
        with col2:
            st.metric("平均血糖", f"{cgm_row['cgm_mean']:.1f} mg/dL")
        with col3:
            st.metric("低血糖时间", f"{cgm_row['cgm_hypo_time']:.1f}%")
        with col4:
            st.metric("血糖波动", f"{cgm_row['cgm_std']:.1f}")
    
    # 运动处方
    st.markdown('<div class="section-header">🏃 运动处方</div>', unsafe_allow_html=True)
    with st.expander("📋 查看详细运动处方（含每项运动的好处）", expanded=True):
        st.write(f"**运动类型:** {', '.join(exercise_prescription['type'])}")
        st.write(f"**频率:** {exercise_prescription['frequency']}")
        st.write(f"**时长:** {exercise_prescription['duration']}")
        st.write(f"**强度:** {exercise_prescription['intensity']}")
        
        st.write("**热身活动:**")
        for item in exercise_prescription['warmup']:
            st.write(f"• {item['name']} ({item['duration']}) - {item['benefit']}")
        
        st.write("**主要训练（含每项运动的好处）:**")
        for item in exercise_prescription['main_exercises']:
            st.success(f"🏋️ {item['name']}: {item['sets']}")
            st.write(f"   ✓ {item['benefit']}")
        
        st.write("**放松活动:**")
        for item in exercise_prescription['cooldown']:
            st.write(f"• {item['name']} ({item['duration']}) - {item['benefit']}")
        
        st.write("**⚠️ 注意事项:**")
        for item in exercise_prescription['precautions']:
            st.warning(item)
        
        st.write("**📅 每周训练计划:**")
        for item in exercise_prescription['weekly_schedule']:
            st.write(f"• {item}")
    
    # 营养处方
    st.markdown('<div class="section-header">🍽️ 营养处方</div>', unsafe_allow_html=True)
    with st.expander("📋 查看详细营养处方（含早中晚吃什么、吃多少）", expanded=True):
        st.write(f"**每日推荐热量:** {nutrition_prescription['daily_calories']} kcal")
        st.write(f"**基础代谢率:** {nutrition_prescription['bmr']} kcal")
        st.write(f"**每日总消耗:** {nutrition_prescription['tdee']} kcal")
        
        st.write("**宏量营养素:**")
        st.write(f"• 碳水化合物: {nutrition_prescription['carbs']['grams']}g ({nutrition_prescription['carbs']['percentage']}%)")
        st.write(f"• 蛋白质: {nutrition_prescription['protein']['grams']}g ({nutrition_prescription['protein']['percentage']}%)")
        st.write(f"• 脂肪: {nutrition_prescription['fat']['grams']}g ({nutrition_prescription['fat']['percentage']}%)")
        
        st.write("**🍴 详细餐食计划:**")
        for meal_name, meal_info in nutrition_prescription['meal_schedule'].items():
            if meal_info.get('calories', 0) > 0:
                st.write(f"**{meal_name}** (约{meal_info['calories']}kcal)")
            else:
                st.write(f"**{meal_name}**")
            st.write(f"碳水: {meal_info['carbs']} | 蛋白质: {meal_info['protein']} | 脂肪: {meal_info['fat']}")
            
            if meal_info.get('options') and len(meal_info['options']) > 0:
                st.write("**食物选择:**")
                for opt in meal_info['options']:
                    st.write(f"  • {opt['food']} {opt['amount']} ({opt['calories']}kcal) - {opt['note']}")
            
            if meal_info.get('sample_meals'):
                st.write("**示例搭配:**")
                for sample in meal_info['sample_meals']:
                    st.write(f"  • {sample}")
            st.write("---")
        
        st.info(f"**特别提示:** {nutrition_prescription['special_note']}")
        st.info(f"**重点营养:** {nutrition_prescription['food_emphasis']}")
    
    # 产品推荐
    st.markdown('<div class="section-header">🛒 产品推荐</div>', unsafe_allow_html=True)
    with st.expander("📋 查看推荐产品", expanded=True):
        cols = st.columns(2)
        for i, product in enumerate(products):
            with cols[i % 2]:
                st.markdown(f"""
                <div class="product-card">
                    <h4>{product['priority']} {product['name']}</h4>
                    <p>{product['description']}</p>
                    <p><strong>使用建议:</strong> {product['usage']}</p>
                </div>
                """, unsafe_allow_html=True)
    
    # ==================== 🚀 显示预测结果 ====================
    if st.session_state.get('prediction_result'):
        pred = st.session_state.prediction_result
        st.markdown('<div class="section-header">📈 3个月血糖预测</div>', unsafe_allow_html=True)
        
        # 风险等级颜色
        risk_colors = {
            'low': '🟢 低风险',
            'medium': '🟡 中等风险',
            'high': '🔴 高风险'
        }
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("预测平均血糖", f"{pred['summary']['mean']:.1f} mg/dL")
        with col2:
            st.metric("风险等级", risk_colors.get(pred['risk_level'], pred['risk_level']))
        with col3:
            st.metric("趋势", pred['summary']['trend'])
        with col4:
            st.metric("血糖范围", f"{pred['summary']['min']:.0f} - {pred['summary']['max']:.0f}")
        
        # 预警信息
        if pred['summary']['days_above_180'] > 10:
            st.warning(f"⚠️ 未来3个月预计有 {pred['summary']['days_above_180']} 天血糖高于180 mg/dL，建议加强管理")
        if pred['summary']['days_below_70'] > 5:
            st.warning(f"⚠️ 未来3个月预计有 {pred['summary']['days_below_70']} 天血糖低于70 mg/dL，注意低血糖风险")
        
        # 显示预测图表
        try:
            import plotly.graph_objects as go
            fig = go.Figure()
            
            # 预测值
            fig.add_trace(go.Scatter(
                y=pred['prediction'],
                mode='lines',
                name='预测血糖',
                line=dict(color='#1f77b4', width=2)
            ))
            
            # 置信区间（填充）
            fig.add_trace(go.Scatter(
                y=pred['upper_bound'],
                mode='lines',
                name='上限 (95%)',
                line=dict(color='rgba(31, 119, 180, 0.2)', width=0),
                showlegend=False
            ))
            fig.add_trace(go.Scatter(
                y=pred['lower_bound'],
                mode='lines',
                name='下限 (95%)',
                line=dict(color='rgba(31, 119, 180, 0.2)', width=0),
                fill='tonexty',
                fillcolor='rgba(31, 119, 180, 0.15)'
            ))
            
            # 添加安全范围参考线
            fig.add_hline(y=180, line_dash="dash", line_color="red", annotation_text="高血糖阈值 (180)")
            fig.add_hline(y=70, line_dash="dash", line_color="orange", annotation_text="低血糖阈值 (70)")
            
            fig.update_layout(
                title='未来90天血糖预测趋势',
                xaxis_title='天数',
                yaxis_title='血糖 (mg/dL)',
                height=400,
                hovermode='x'
            )
            st.plotly_chart(fig, use_container_width=True)
        except Exception as e:
            st.warning(f"图表生成失败: {str(e)}")
    # ==================== 预测结果展示结束 ====================
    
    # PDF导出
    st.markdown("---")
    if st.button("📥 导出PDF报告", type="primary"):
        with st.spinner("生成PDF中..."):
            try:
                pdf_buffer = create_detailed_pdf(user_data, cgm_row, exercise_prescription, nutrition_prescription, products)
                st.download_button(
                    label="📄 下载PDF报告",
                    data=pdf_buffer,
                    file_name=f"PERSEUS_{user_data.get('name', 'user')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                    mime="application/pdf",
                    key="pdf_download"
                )
                st.success("✅ PDF生成成功！点击上方按钮下载")
            except Exception as e:
                st.error(f"❌ PDF生成失败: {str(e)}")

else:
    st.info("👆 请填写上方信息并点击「生成个性化报告」")

st.markdown("---")
st.markdown("*🏥 PERSEUS系统 v2.0 | 个性化健康管理*")
