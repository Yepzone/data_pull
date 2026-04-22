import pandas as pd
import re
import warnings
warnings.filterwarnings('ignore')

# ============================================================
# 读取数据
# ============================================================
df_qa = pd.read_csv('QA任务时长统计.csv')
df_design = pd.read_excel('家庭任务设计 (2).xlsx', header=0)

print(f'QA时长表行数: {len(df_qa)}')
print(f'任务设计表行数: {len(df_design)}')
print()

# ============================================================
# 工具函数
# ============================================================
def normalize(s):
    if not isinstance(s, str):
        return ''
    s = s.strip()
    s = re.sub(r'[/／]', '/', s)
    s = re.sub(r'\s+', ' ', s)
    s = s.replace('T 恤', 'T恤').replace('T恤', 'T-Shirt')
    return s.lower()


# ============================================================
# 构建任务设计表的匹配映射
# ============================================================
# 任务名 -> 任务ID (标准化)
design_name_to_id = {}
design_norm_to_id = {}

for _, row in df_design.iterrows():
    task_name = row.iloc[3]   # 长时间桌面任务
    task_id = row.iloc[5]     # 任务ID
    if pd.isna(task_name) or pd.isna(task_id):
        continue
    task_name = str(task_name).strip()
    task_id = str(task_id).strip()
    design_name_to_id[task_name] = task_id
    design_norm_to_id[normalize(task_name)] = task_id


# ============================================================
# 中文任务名 -> 任务ID 的手工映射
# ============================================================
zh_task_to_id = {
    '擦拭碗盘':      'HM_LV_CL_030',
    '叠衣服':        'HM_BR_FB_050',
    '书本收纳':       'HM_LV_OS_068',
    '整理碗筷':       'HM_LV_CL_034',
    '整理袜子':       'HM_BR_FB_064',
    '整理名片/会员卡/银行卡': 'HM_LV_OS_074',
    '整理耳机线/数据线':  'HM_LV_OS_012',
    '量取调料':       'HM_KC_MS_036',
    '食品密封':       'HM_LV_PL_037',
    '折叠短袖T恤':    'HM_BR_FB_054',
    '折叠长袖睡衣':    'HM_BR_FB_057',
    '折叠长裤':       'HM_BR_FB_051',
    '折叠毛巾':       'HM_BR_FB_059',
    '折叠长袖外套':    'HM_BR_FB_055',
    '折叠整理袜子':    'HM_BR_FB_064',
    '折叠夏季短裤':    'HM_BR_FB_052',
    '擦拭梳子':       None,   # 在设计表中找不到
    '擦拭水槽':       None,   # 在设计表中找不到
    '用抹布擦拭碗盘':   None,   # 在设计表中找不到
    '拆解玩具':       'HM_LV_DD_001',
    '折叠毛衣':       'HM_BR_FB_056',
    '折叠裙子':       'HM_BR_FB_053',
    '整理指甲刀套装':   'HM_LV_OS_077',
    '电池安装':       'HM_LV_PL_025',
    '折叠衬衫':       'HM_BR_FB_050',
    '折叠围巾/丝巾':   'HM_BR_FB_058',
    '整理皮带':       'HM_BR_FB_013',
    '打包发货':       'HM_LV_AB_080',
    '擦拭货架':       None,
    '擦拭冷藏柜':      None,
    '收拾洗漱用品':     'HM_LV_OS_072',
    '包装水果':       'HM_KC_PL_101',
    '整理货物':       'HM_LV_OS_102',
    '整理蔬菜':       None,
    '擦拭推车':       None,
    '买菜':          None,
    '买瓜子':         None,
    '货物上架':        None,
    '收银':          None,
    '水壶喷灌蔬菜':     None,
    '客房打扫':        None,
    '未指定任务':       None,
    '整理零食、调料或玩具': 'HM_LV_OS_102',
}


# ============================================================
# 英文任务名 -> 中文名的映射（用于匹配）
# ============================================================
en_to_zh = {
    'fold short-sleeve  t-shirts': '折叠短袖T恤',
    'fold long-sleeve pajamas':   '折叠长袖睡衣',
    'food sealing':               '食品密封',
    'fold long-sleeve coats':    '折叠长袖外套',
    'fold and organize socks':  '折叠整理袜子',
    'fold summer shorts':       '折叠夏季短裤',
    'wipe the comb':             '擦拭梳子',
    'wipe the sink':             '擦拭水槽',
    'take apart the toy':        '拆解玩具',
    'fold sweaters':            '折叠毛衣',
    'fold skirts':               '折叠裙子',
    'fold  shirts':             '折叠衬衫',
    'fold shirts':               '折叠衬衫',
    'fold scarves / silk scarves': '折叠围巾/丝巾',
    'organize belts':           '整理皮带',
    'packing and shipping parcels': '打包发货',
    'organize earphones/data cables': '整理耳机线/数据线',
    'organize business cards/membership cards/bank cards': '整理名片/会员卡/银行卡',
}


# ============================================================
# 为 QA 每一行填充任务ID
# ============================================================
print('开始匹配...')
print(f'{"序号":<4} {"任务":<30} {"英译中":<15} {"匹配来源":<20} {"任务ID":<15}')
print('-' * 90)

matched_count = 0
for i, row in df_qa.iterrows():
    task = str(row['任务']).strip()
    zh_name = str(row['英译中中文名']) if pd.notna(row['英译中中文名']) else ''
    existing_id = str(row['任务ID']) if pd.notna(row['任务ID']) else ''

    # 如果已有ID，跳过（保留原值）
    if existing_id and existing_id != 'nan' and not existing_id.startswith('HM'):
        existing_id = ''

    matched_id = ''

    if existing_id and existing_id not in ('', 'nan'):
        matched_id = existing_id
        source = '已有'

    # 1. 先查中文 -> 英文翻译 -> 设计表ID
    if not matched_id and zh_name:
        norm_zh = normalize(zh_name)
        if norm_zh in en_to_zh:
            zh_key = en_to_zh[norm_zh]
            if zh_key in zh_task_to_id:
                matched_id = zh_task_to_id[zh_key]
                source = f'英译中->{zh_key}'
            elif zh_key in design_name_to_id:
                matched_id = design_name_to_id[zh_key]
                source = f'英译中->设计表'
            elif zh_key in design_norm_to_id:
                matched_id = design_norm_to_id[norm_zh]
                source = '英译中->设计表(标准化)'

    # 2. 直接中文名 -> 设计表ID
    if not matched_id:
        if task in design_name_to_id:
            matched_id = design_name_to_id[task]
            source = '设计表'
        elif task in zh_task_to_id:
            matched_id = zh_task_to_id[task]
            source = '手工映射'

    # 3. 标准化匹配
    if not matched_id:
        norm_task = normalize(task)
        if norm_task in design_norm_to_id:
            matched_id = design_norm_to_id[norm_task]
            source = '设计表(标准化)'
        elif norm_task in en_to_zh:
            zh_key = en_to_zh[norm_task]
            if zh_key in zh_task_to_id:
                matched_id = zh_task_to_id[zh_key]
                source = '英文->手工'
            elif zh_key in design_name_to_id:
                matched_id = design_name_to_id[zh_key]
                source = '英文->设计表'

    # 4. 特殊清理
    if not matched_id:
        # 处理 "折叠短袖T恤" 等变体
        if '短袖' in task or 't-shirt' in task.lower():
            matched_id = 'HM_BR_FB_054'
            source = '短袖T恤'
        elif '长袖睡衣' in task or 'pajama' in task.lower():
            matched_id = 'HM_BR_FB_057'
            source = '长袖睡衣'
        elif '长裤' in task:
            matched_id = 'HM_BR_FB_051'
            source = '长裤'
        elif '裙子' in task or 'skirt' in task.lower():
            matched_id = 'HM_BR_FB_053'
            source = '裙子'
        elif '毛衣' in task or 'sweater' in task.lower():
            matched_id = 'HM_BR_FB_056'
            source = '毛衣'
        elif '衬衫' in task or 'shirt' in task.lower():
            matched_id = 'HM_BR_FB_050'
            source = '衬衫'
        elif '毛巾' in task or 'towel' in task.lower():
            matched_id = 'HM_BR_FB_059'
            source = '毛巾'
        elif '短裤' in task or 'short' in task.lower():
            matched_id = 'HM_BR_FB_052'
            source = '短裤'
        elif '长袖外套' in task or 'long-sleeve coat' in task.lower():
            matched_id = 'HM_BR_FB_055'
            source = '长袖外套'
        elif '睡衣' in task:
            matched_id = 'HM_BR_FB_057'
            source = '睡衣'
        elif '围巾' in task or '丝巾' in task or 'scarf' in task.lower():
            matched_id = 'HM_BR_FB_058'
            source = '围巾/丝巾'
        elif '电池安装' in task:
            matched_id = 'HM_LV_PL_025'
            source = '电池安装'
        elif '整理零食' in task or '整理零食、调料或玩具' in task:
            matched_id = 'HM_LV_OS_102'
            source = '零食收纳'
        elif '书本收纳' in task:
            matched_id = 'HM_LV_OS_068'
            source = '书本收纳'
        elif '量取调料' in task:
            matched_id = 'HM_KC_MS_036'
            source = '量取调料'
        elif '客房打扫' in task:
            matched_id = None
            source = '无对应设计'

    if matched_id:
        matched_count += 1

    display_id = matched_id if matched_id else '(未匹配)'
    print(f'{i:<4} {task[:28]:<30} {zh_name[:13]:<15} {source:<20} {display_id:<15}')

    # 更新 DataFrame
    if matched_id:
        df_qa.at[i, '任务ID'] = matched_id
    elif existing_id and existing_id not in ('', 'nan'):
        pass  # 保持原值

print()
print(f'匹配结果: {matched_count}/{len(df_qa)} 行已填充任务ID')

# ============================================================
# 保存
# ============================================================
output_path = 'QA任务时长统计_已填充ID.csv'
df_qa.to_csv(output_path, index=False, encoding='utf-8-sig')
print(f'已保存到: {output_path}')
