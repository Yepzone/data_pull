import pandas as pd
import numpy as np
import sys
sys.stdout.reconfigure(encoding='utf-8')

BASE_PATH = r'C:\Users\13443\Desktop\task_analyze'

print('=== V2.5任务统计 ===')

# ============================================
# 一、数据读取
# ============================================

# v2.5-QA.csv：数据来源
df_qa = pd.read_csv(f'{BASE_PATH}\\v2.5-QA.csv', encoding='utf-8-sig', low_memory=False)

# 家庭任务设计(4).xlsx：任务ID和任务名定义
df_id = pd.read_excel(f'{BASE_PATH}\\家庭任务设计 (4).xlsx')
df_id = df_id[['任务ID', '任务名称', '英文简称']].copy()
df_id.columns = ['任务ID', '中文名', '英文名']
df_id['中文名'] = df_id['中文名'].astype(str).str.strip()
df_id['英文名'] = df_id['英文名'].astype(str).str.strip()

# ============================================
# 二、任务名标准化函数
# ============================================

def normalize_task_name(name):
    if pd.isna(name):
        return name
    name = str(name).strip()
    name = name.replace(' / ', '/').replace('\\', '/')
    name = ' '.join(name.split())
    return name

# ============================================
# 三、从ID表构建标准映射
# ============================================

id_mapping = {}
for _, row in df_id.iterrows():
    task_id = row['任务ID']
    chinese_name = row['中文名']
    english_name = row['英文名']

    if pd.notna(chinese_name):
        normalized = normalize_task_name(chinese_name)
        id_mapping[normalized] = {'任务ID': task_id, '任务名': chinese_name}

    if pd.notna(english_name):
        normalized_en = str(english_name).strip().lower()
        id_mapping[normalized_en] = {'任务ID': task_id, '任务名': chinese_name}

# ============================================
# 四、手动映射规则（处理格式差异和特殊情况）
#    所有映射目标必须是ID表中存在的任务
# ============================================
# 手动映射分类说明
# 一、斜杠/空格格式差异（QA名与ID表格式不一致，如「/」vs「 / 」、拼写差异）
# 二、中文直映映射（QA名与ID表完全一致，直接对应）
# 三、词义/表达差异（任务含义相同但措辞不同，需词义判断）
# 四、英文任务名映射（英文QA名翻译为中文后映射）
# 五、标记为None（ID表中无对应任务）
# ============================================

manual_mapping = {

    # ---- 一、斜杠/空格格式差异 ----
    # QA数据用 "/"，ID表标准名为 " / "
    '分拣乐高/积木':          '分拣乐高 / 积木零件',
    '分拣乐高/积木零件':      '分拣乐高 / 积木零件',
    '分装棉签/牙签':          '分装棉签 / 牙签',
    '叠围巾/丝巾':            '叠围巾 / 丝巾',
    '叠连衣裙/长裙':          '叠连衣裙 / 长裙',
    '叠毛衣/针织衫':          '叠毛衣 / 针织衫',

    # ---- 二、中文直映映射 ----
    '折叠桌布':              '折叠桌布',
    '丝绸手帕熨烫':          '丝绸手帕熨烫',
    '棉质衣物熨烫':          '棉质衣物熨烫',
    '缠绕装饰环':            '缠绕装饰环',
    '解开打结的粗线':        '解开打结的粗线',
    '量取调料':              '量取调料',
    '削铅笔':                '削铅笔',
    '削美术铅笔':            '削美术铅笔',
    '扭铁丝艺术品':          '扭铁丝艺术品',
    '抽纸盒换抽纸':          '抽纸盒换抽纸',
    '清洁风扇':              '清理风扇',
    '给球打气':              '给球打气',
    '粘毛球':                '去毛球',

    # ---- 三、词义/表达差异 ----
    # 词序/表述差异
    '洗牌整理uno卡':          'uno牌洗牌理牌',
    '扑克扇形整理发牌':       '扑克发牌扇形整理',
    '整理充电线头':           '整理线材充电头',
    '整理名片/会员卡/银行卡': '整理卡片入卡包',
    '整理耳机线/数据线':      '整理线材充电头',
    '盛汤入碗':               '盛汤分碗',
    '把叠好的星星放入罐子':  '折星星入罐',
    # 服装类
    '叠短裤':                '叠夏装短裤',
    '叠夏季短裤':            '叠夏装短裤',
    '叠外套':                '叠长袖秋冬外套',
    '叠层厚长袖秋冬外套':    '叠长袖秋冬外套',
    '叠衬衫':                '叠衬衣',
    '折叠衬衣':              '叠衬衣',
    '叠长袖睡衣':            '叠长袖睡衣睡裤',
    '叠长袖睡衣及睡裤':      '叠长袖睡衣睡裤',
    '叠袜子':                '整理袜子',
    '袜子配对折叠':          '整理袜子',
    '叠裙子':                '叠连衣裙 / 长裙',
    # 分类/分拣混淆
    '分类坚果/豆子':          '分拣坚果/豆子',
    '分类棋子类':             '分拣棋子',
    # 其他语义差异
    '书本收纳':              '书本收纳整理',
    '整理零食、调料或玩具': '整理玩具',
    '整理碗筷':              '厨卫餐具清洁整理',
    '用抹布擦拭碗盘':        '厨卫餐具清洁整理',
    '擦拭碗盘':              '厨卫餐具清洁整理',
    '擦拭梳子':              '擦拭首饰',
    '擦拭珠宝':              '擦拭首饰',
    '分装收纳袋':            '分装保鲜袋',
    '匹配并组装螺丝螺母':    '螺丝螺母配对组装',
    '取用调料':              '量取调料',
    '收拾洗漱用品':          '整理洗漱用品',
    '整理皮带':              '整理腰带',
    '活页夹内页':            '活页本装内芯',
    '清洁键盘':              '清理键盘',
    '清洁鼠标和鼠标垫':      '清理鼠标与鼠标垫',
    '电池安装':              '电池更换',
    '积木分类与收纳':        '积木分类收纳',
    '系蝴蝶结':              '丝带打蝴蝶结',
    '组装简易家具':          '简易家具组装',
    '装订试卷':              '装试卷',
    '装试卷':                '装试卷',
    '食品密封':              '食品封口',
    '水果拼盘':              '水果摆盘',
    '包装水果':              '水果摆盘',
    '变形金刚组装':          '变形金刚拼装',
    '模型组装(乐高/高达)':   '模型拼装（乐高/高达）',
    '滑动笔袋收纳':          '滑动笔盒收纳',
    '叠短袖T恤':             '叠短袖夏装 T 恤',
    '叠短袖':                '叠短袖夏装 T 恤',
    '叠短袖夏装T恤':         '叠短袖夏装 T 恤',
    '清理桌面':              '收拾桌面',
    '给球充气':              '给球打气',

    # ---- 四、英文表述 ----
    'loose-leaf binder insert':   '活页本装内芯',
    'portioning storage bags':    '分装保鲜袋',
    'kitchen and bathroom utensils cleaning and tidying': '厨卫餐具清洁整理',
    'replace the light bulb':     '换灯泡',

    # ---- 五、v2.5数据源特殊写法 ----
    '整理药品':              '药箱收纳',
    '替换卷纸架上的卷纸':    '卷纸架换卷纸',
    '打包邮寄包裹':          '邮寄包裹打包',
    '钻头更换及复位':       '批头换装归位',
    '解纽扣':                '解开纽扣',
    '扭扭线艺术品':          '扭铁丝艺术品',
}

manual_mapping_lower = {k.lower(): v for k, v in manual_mapping.items()}

# ============================================
# 五、映射函数：只处理能精确映射到ID表的任务
# ============================================

def get_mapped_task(task_name):
    if pd.isna(task_name):
        return None, None

    normalized = normalize_task_name(task_name)
    lower_name = str(task_name).strip().lower()

    # 1. 优先 manual_mapping
    if lower_name in manual_mapping_lower:
        mapped = manual_mapping_lower[lower_name]
        # 在ID表中查找映射后的任务名
        match = df_id[df_id['中文名'].str.strip() == mapped]
        if len(match) > 0:
            return mapped, match.iloc[0]['任务ID']
        # 映射目标在ID表中不存在，跳过
        return None, None

    # 2. 标准化后直接匹配ID表
    if normalized in id_mapping:
        return id_mapping[normalized]['任务名'], id_mapping[normalized]['任务ID']

    # 3. 小写匹配英文简称
    if lower_name in id_mapping:
        return id_mapping[lower_name]['任务名'], id_mapping[lower_name]['任务ID']

    # 4. 无法匹配，返回 None（静默跳过，不进统计）
    return None, None

# ============================================
# 六、应用映射
# ============================================

df_qa['映射后任务名'], df_qa['任务ID'] = zip(
    *df_qa['任务描述'].apply(get_mapped_task)
)

# 过滤掉无法映射的记录
df_mapped = df_qa[df_qa['任务ID'].notna()].copy()

print(f'总记录数: {len(df_qa)}')
print(f'成功映射: {len(df_mapped)}')
print(f'未映射（跳过）: {len(df_qa) - len(df_mapped)}')

# ============================================
# 七、按ID表顺序生成统计
# ============================================

stats_list = []

for _, row in df_id.iterrows():
    task_id = row['任务ID']
    chinese_name = row['中文名']
    english_name = row['英文名']

    if pd.isna(task_id):
        continue

    task_records = df_mapped[df_mapped['任务ID'] == task_id]
    record_count = len(task_records)
    total_duration = task_records['原始上送时长'].sum()
    valid_duration = task_records['实际可用时长'].sum()

    stats_list.append({
        '任务ID': task_id,
        '中文名': chinese_name,
        '英文名': english_name,
        '记录数': record_count,
        '原始上送时长(分钟)': round(total_duration, 2),
        '原始上送时长(小时)': round(total_duration / 60, 2),
        '有效时长(分钟)': round(valid_duration, 2),
        '有效时长(小时)': round(valid_duration / 60, 2),
        '状态': '已采集' if record_count > 0 else '未采集'
    })

stats_df = pd.DataFrame(stats_list)

# ============================================
# 八、构建未映射任务列表
# ============================================

df_unmapped = df_qa[df_qa['任务ID'].isna()].copy()
unmapped_grouped = df_unmapped.groupby('任务描述').agg(
    记录数=('任务描述', 'count'),
    原始时长=('原始上送时长', 'sum'),
    有效时长=('实际可用时长', 'sum')
).reset_index()
unmapped_grouped.columns = ['中文名', '记录数', '原始时长', '有效时长']
unmapped_grouped['任务ID'] = ''
unmapped_grouped['英文名'] = ''
unmapped_grouped['原始上送时长(分钟)'] = round(unmapped_grouped['原始时长'], 2)
unmapped_grouped['原始上送时长(小时)'] = round(unmapped_grouped['原始时长'] / 60, 2)
unmapped_grouped['有效时长(分钟)'] = round(unmapped_grouped['有效时长'], 2)
unmapped_grouped['有效时长(小时)'] = round(unmapped_grouped['有效时长'] / 60, 2)
unmapped_grouped['状态'] = '未映射'
unmapped_grouped = unmapped_grouped[['任务ID', '中文名', '英文名', '记录数',
                                       '原始上送时长(分钟)', '原始上送时长(小时)',
                                       '有效时长(分钟)', '有效时长(小时)', '状态']]
unmapped_df = unmapped_grouped

# ============================================
# 九、汇总与输出
# ============================================

unmapped_total_records = int(unmapped_df['记录数'].sum())
unmapped_total_duration = unmapped_df['原始上送时长(分钟)'].sum()
unmapped_total_valid = unmapped_df['有效时长(分钟)'].sum()

collected_count = len(stats_df[stats_df['记录数'] > 0])
total_records = int(stats_df['记录数'].sum()) + unmapped_total_records
total_duration = stats_df['原始上送时长(分钟)'].sum() + unmapped_total_duration
total_valid = stats_df['有效时长(分钟)'].sum() + unmapped_total_valid

print('=' * 80)
print('V2.5任务完成情况统计表')
print('=' * 80)
print(f'任务ID表总任务数: {len(stats_df)}')
print(f'已采集任务数: {collected_count}')
print(f'总记录数: {total_records}')
print(f'原始上送时长总和: {total_duration:.2f} ({total_duration/60:.2f}小时)')
print(f'有效时长总和: {total_valid:.2f} ({total_valid/60:.2f}小时)')
print('=' * 80)

# 添加汇总行
summary_row = pd.DataFrame([{
    '任务ID': '',
    '中文名': '汇总',
    '英文名': '',
    '记录数': int(total_records),
    '原始上送时长(分钟)': round(total_duration, 2),
    '原始上送时长(小时)': round(total_duration / 60, 2),
    '有效时长(分钟)': round(total_valid, 2),
    '有效时长(小时)': round(total_valid / 60, 2),
    '状态': '',
}])
unmapped_with_summary = pd.concat([unmapped_df, summary_row], ignore_index=True)
unmapped_with_summary.insert(0, '序号', [''] * len(unmapped_with_summary))

# 主表加序号
stats_df_with_summary = stats_df.copy()
stats_df_with_summary.insert(0, '序号', range(1, len(stats_df_with_summary) + 1))

# 拼接：主表 + 未映射区 + 汇总行
final_df = pd.concat([stats_df_with_summary, unmapped_with_summary], ignore_index=True)

output_path = f'{BASE_PATH}\\04_v25_analysis\\v2.5任务完成情况统计_new.csv'
final_df.to_csv(output_path, index=False, encoding='utf-8-sig')
print(f'已保存: {output_path}')
print(f'未映射任务数: {len(unmapped_df)}')
print('全部完成！')
