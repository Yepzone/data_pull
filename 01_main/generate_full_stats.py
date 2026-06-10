import pandas as pd
import numpy as np
import sys
sys.stdout.reconfigure(encoding='utf-8')

BASE_PATH = r'C:\Users\13443\Desktop\task_analyze'

# ============================================
# 第1部分：任务映射
# ============================================
print('=== 第1步：任务映射 ===')

# 读取两个表
df_qa = pd.read_csv(f'{BASE_PATH}\\QA.csv', encoding='gbk', low_memory=False)
# 使用家庭任务设计表（按该表的顺序）
df_id = pd.read_excel(f'{BASE_PATH}\\家庭任务设计 (4).xlsx')
df_id = df_id[['任务ID', '任务名称', '英文简称']].copy()
df_id.columns = ['任务ID', '中文名', '英文名']
df_id['中文名'] = df_id['中文名'].astype(str).str.strip()
df_id['英文名'] = df_id['英文名'].astype(str).str.strip()

# 创建任务名标准化映射函数
def normalize_task_name(name):
    if pd.isna(name):
        return name
    name = str(name).strip()
    name = name.replace(' / ', '/').replace('\\', '/')
    name = ' '.join(name.split())
    return name

# 读取任务ID表并创建映射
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
# 手动映射分类说明
# ============================================
# 一、斜杠/空格格式差异（QA名与ID表格式不一致，如「/」vs「 / 」、拼写差异）
# 二、中文直映映射（QA名与ID表完全一致，直接对应）
# 三、词义/表达差异（任务含义相同但措辞不同，需词义判断）
# 四、英文任务名映射（英文QA名翻译为中文后映射）
# 五、标记为None（ID表中无对应任务）
# ============================================

manual_mapping = {

    # ---- 一、斜杠/空格格式差异 ----
    '分拣乐高/积木':          '分拣乐高 / 积木零件',
    '分拣乐高/积木零件':      '分拣乐高 / 积木零件',
    '分装棉签/牙签':          '分装棉签 / 牙签',
    '叠围巾/丝巾':            '叠围巾 / 丝巾',
    '叠连衣裙/长裙':          '叠连衣裙 / 长裙',
    '叠毛衣/针织衫':          '叠毛衣 / 针织衫',

    # ---- 二、中文直映映射 ----
    '分装纽扣':              '分装纽扣',
    '拼七巧板':              '拼七巧板',
    '折星星入罐':            '折星星入罐',
    '组装玩具':              '组装玩具',
    '拆卸玩具':              '拆卸玩具',
    '折叠桌布':              '折叠桌布',
    '电池更换':              '电池更换',
    '去毛球':                '去毛球',
    '包书皮':                '包书皮',
    '清洁眼镜':              '清洁眼镜',
    '拆包裹':                '拆包裹',
    '更换枕套':              '更换枕套',
    '制作香囊':              '制作香囊',
    '编中国结':              '编中国结',
    '拼鲁班锁':              '拼鲁班锁',
    '拼拼图':                '拼拼图',
    '卷瑜伽垫':              '卷瑜伽垫',
    '麻将花色排序':          '麻将花色排序',
    '穿袜子':                '穿袜子',
    '穿裤子':                '穿裤子',
    '丝绸手帕熨烫':          '丝绸手帕熨烫',
    '棉质衣物熨烫':          '棉质衣物熨烫',
    '量取调料':              '量取调料',
    '削铅笔':                '削铅笔',
    '削美术铅笔':            '削美术铅笔',
    '解开打结的粗线':        '解开打结的粗线',
    '缠绕装饰环':            '缠绕装饰环',
    '整理文件':              '整理文件',
    '零食收纳':              '零食收纳',
    '收拾桌面':              '收拾桌面',
    '衣物及内衣晾晒':        '衣物内衣晾晒',
    '更换垃圾袋':            '更换垃圾袋',
    '清洁风扇':              '清理风扇',
    '给球打气':              '给球打气',
    '扭铁丝艺术品':          '扭铁丝艺术品',
    '抽纸盒换抽纸':          '抽纸盒换抽纸',
    '整理药品':               '药箱收纳',
    '替换卷纸架上的卷纸':    '卷纸架换卷纸',
    '替换纸巾盒中的纸巾':    '抽纸盒换抽纸',

    # ---- 三、词义/表达差异 ----
    # 词序/表述差异
    '洗牌整理uno卡':          'uno牌洗牌理牌',
    '扑克扇形整理发牌':       '扑克发牌扇形整理',
    '整理名片/会员卡/银行卡': '整理卡片入卡包',
    '整理耳机线/数据线':      '整理线材充电头',
    '整理回形针/长尾夹':      '整理回形针/长尾夹',
    '叠长袖睡衣及睡裤':       '叠长袖睡衣睡裤',
    '把叠好的星星放入罐子':  '折星星入罐',
    '盛汤入碗':               '盛汤分碗',
    '打包邮寄包裹':            '邮寄包裹打包',
    # 服装类
    '叠夏季短裤':            '叠夏装短裤',
    '叠短裤':                '叠夏装短裤',
    '叠短袖':                '叠短袖夏装 T 恤',
    '折叠衬衣':              '叠衬衣',
    '叠外套':                '叠长袖秋冬外套',
    '叠层厚长袖秋冬外套':     '叠长袖秋冬外套',
    '叠衬衫':                '叠衬衣',
    '叠袜子':                '整理袜子',
    '叠长袖睡衣':            '叠长袖睡衣睡裤',
    # 分类/分拣混淆
    '分类坚果/豆子':          '分拣坚果/豆子',
    '分类棋子类':             '分拣棋子',
    # 其他语义差异
    '书本收纳':              '书本收纳整理',
    '整理零食、调料或玩具':  '整理玩具',
    '整理碗筷':              '厨卫餐具清洁整理',
    '用抹布擦拭碗盘':        '厨卫餐具清洁整理',
    '擦拭碗盘':              '厨卫餐具清洁整理',
    '擦拭水槽':              '厨卫餐具清洁整理',
    '清洁水槽':              '厨卫餐具清洁整理',
    '擦拭铁盆':              '厨卫餐具清洁整理',
    '厨房及浴室用具清洁整理': '厨卫餐具清洁整理',
    '擦拭珠宝':              '擦拭首饰',
    '擦拭梳子':              '擦拭首饰',
    '分装收纳袋':            '分装保鲜袋',
    '匹配并组装螺丝螺母':    '螺丝螺母配对组装',
    '取用调料':              '量取调料',
    '叠短袖T恤':             '叠短袖夏装 T 恤',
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
    '整理充电线头':           '整理线材充电头',
    '滑动笔袋收纳':          '滑动笔盒收纳',
    '清理桌面':              '收拾桌面',
    '给球充气':              '给球打气',
    '粘毛球':                '去毛球',
    '做纸风车':              '制作纸风车',
    '钥匙开锁上锁':          '钥匙开锁关锁',
    '扭扭线艺术品':          '扭铁丝艺术品',
    '做流苏装饰':            '做流苏挂饰',
    '替换纸巾盒中的纸巾':    '抽纸盒换抽纸',
    '整理找零钱抽屉':        '整理零钱收银箱',

    # ---- 四、标记为None（无对应任务） ----
    '叠衣服': None,           # 与「穿衣服」不同，ID表中无对应任务
    '扑克花色大小排序': None,
    '客房打扫': None,         # 家政保洁类，ID表中无对应任务
    '买瓜子': None,
    '买菜': None,
    '擦拭冷藏柜': None,
    '擦拭推车': None,
    '擦拭货架': None,
    '整理蔬菜': None,
    '整理货品': None,
    '整理货物': None,
    '货物上架': None,
    '未指定任务': None,
    '水壶喷灌蔬菜': None,
    '收银': None,

    # ---- 五、英文任务名映射 ----
    'fold towels': '叠毛巾',
    'put together a tangram': '拼七巧板',
    'repack cotton swabs / toothpicks': '分装棉签 / 牙签',
    'polish jewelry': '擦拭首饰',
    'sort the chess pieces': '分拣棋子',
    'organize belts': '整理腰带',
    'fold thousand paper cranes': '折千纸鹤',
    'fold summer shorts': '叠夏装短裤',
    'fold shirts': '叠衬衣',
    'fold short-sleeve t-shirts': '叠短袖夏装 T 恤',
    'fold long pants': '叠长裤',
    'fold paper airplane': '折纸飞机',
    'fold paper boat': '折纸船',
    'wipe the watch': '擦拭手表',
    'wipe the water cup': '擦拭水杯',
    'playing card suit and rank order': '扑克花色数字排序',
    'put folded stars into a jar': '折星星入罐',
    'disassemble and assemble ballpoint pen': '拆装圆珠笔',
    'organize the nail clipper set': '整理指甲刀套装',
    'fold scarves / silk scarves': '叠围巾 / 丝巾',
    'clean glasses': '清洁眼镜',
    'clean keyboard': '清理键盘',
    'clean the mouse and mouse pad': '清理鼠标与鼠标垫',
    'clean the phone': '清洁手机',
    'fold sweaters': '叠毛衣 / 针织衫',
    'organize the drawer': '整理抽屉',
    'organize cosmetic samples': '整理化妆品小样',
    'take apart the toy': '拆卸玩具',
    'unpack the package': '拆包裹',
    'pack test papers': '装试卷',
    'fold long-sleeve coats': '叠长袖秋冬外套',
    'fold skirts': '叠连衣裙 / 长裙',
    'fold long-sleeve pajamas': '叠长袖睡衣睡裤',
    'fold long-sleeved pajamas and pajama pants': '叠长袖睡衣睡裤',
    'assemble the toy': '组装玩具',
    'assemble toys': '组装玩具',
    'packing and shipping parcels': '邮寄包裹打包',
    'collage leaf painting': '拼贴树叶画',
    'make paper windmill': '制作纸风车',
    'make sachets': '制作香囊',
    'tie bows with ribbons': '丝带打蝴蝶结',
    'tie knot': '领带打结',
    'weaving chinese knots': '编中国结',
    'inflate the ball': '给球打气',
    'replace the garbage bag': '更换垃圾袋',
    'replace the roll paper on the roll paper holder': '卷纸架换卷纸',
    'sliding pencil case storage': '滑动笔盒收纳',
    'snack storage': '零食收纳',
    'sort nuts / beans': '分拣坚果/豆子',
    'food sealing': '食品封口',
    'layered long-sleeved autumn and winter coat': '叠长袖秋冬外套',
    'assemble lu ban lock': '拼鲁班锁',
    'assemble the photo frame': '组装相框',
    'match and assemble screws with nuts': '螺丝螺母配对组装',
    'measure the seasonings': '量取调料',
    'organize paper clips/long-tail clips': '整理回形针/长尾夹',
    'fruit platter': '水果摆盘',
    'disassemble and assemble watch straps': '拆装手表表带',
    'do puzzles': '拼拼图',
    'fan collating of dealt cards': '扑克发牌扇形整理',
    'mahjong suit order': '麻将花色排序',
    'wipe the sink': '厨卫餐具清洁整理',
    'wipe the comb': '擦拭首饰',
    'repack buttons': '分装纽扣',
    'organize the change cash drawer': '整理零钱收银箱',
    'change the pillowcase': '更换枕套',
    'replace the refill fluid': '更换补充液',
    'bit replacement and resetting': '批头换装归位',
    '钻头更换及复位': '批头换装归位',
}

# 创建最终映射
# 将manual_mapping的key统一转成小写
manual_mapping_lower = {k.lower(): v for k, v in manual_mapping.items()}

def get_mapped_task(task_name):
    if pd.isna(task_name):
        return task_name, None
    
    normalized = normalize_task_name(task_name)
    lower_name = str(task_name).strip().lower()
    
    if lower_name in manual_mapping_lower:
        mapped = manual_mapping_lower[lower_name]
        if mapped is None:
            return '未分类', None
        match = df_id[df_id['中文名'].str.strip() == mapped]
        if len(match) > 0:
            return mapped, match.iloc[0]['任务ID']
        return mapped, None
    
    if normalized in id_mapping:
        return id_mapping[normalized]['任务名'], id_mapping[normalized]['任务ID']
    
    if lower_name in id_mapping:
        return id_mapping[lower_name]['任务名'], id_mapping[lower_name]['任务ID']
    
    return task_name, None

# 应用映射
df_qa['映射后任务名'], df_qa['任务ID'] = zip(*df_qa['任务描述'].apply(get_mapped_task))

print(f'总记录数: {len(df_qa)}')
mapped_count = len(df_qa.groupby('映射后任务名'))
print(f'共映射到 {mapped_count} 个任务')

# 筛选已审批和已审批-无效片段过长的记录
df_qa_approved = df_qa[df_qa['审批状态'].isin(['已审批', '已审批-无效片段过长'])].copy()
print(f'已审批记录数: {len(df_qa_approved)}')
print('映射完成')

# ============================================
# 第2部分：生成完整统计表
# ============================================
print()
print('=== 第2步：生成完整统计表 ===')

# 按任务ID表顺序统计
stats_list = []

for _, row in df_id.iterrows():
    task_id = row['任务ID']
    chinese_name = row['中文名']
    english_name = row['英文名']
    
    if pd.isna(task_id):
        continue
    
    if task_id == 'nullID':
        task_records_approved = df_qa_approved[df_qa_approved['映射后任务名'] == chinese_name]
        task_records_all = df_qa[df_qa['映射后任务名'] == chinese_name]
    else:
        task_records_approved = df_qa_approved[df_qa_approved['任务ID'] == task_id]
        task_records_all = df_qa[df_qa['任务ID'] == task_id]
    
    record_count = len(task_records_approved)
    total_duration = task_records_all['原始上送时长'].sum()  # 原始上送时长用全部记录
    invalid_duration = task_records_approved['无效时长'].sum()
    valid_duration = total_duration - invalid_duration
    
    stats_list.append({
        '任务ID': task_id,
        '中文名': chinese_name,
        '英文名': english_name,
        '记录数': record_count,
        '原始上送时长(分钟)': round(total_duration, 2),
        '原始上送时长(小时)': round(total_duration / 60, 2),
        '有效时长总和(分钟)': round(valid_duration, 2),
        '有效时长总和(小时)': round(valid_duration / 60, 2),
        '状态': '已采集' if record_count > 0 else '未采集'
    })

stats_df = pd.DataFrame(stats_list)

# 添加"未映射"部分 - 只包含真正未映射的记录（任务ID为None）
unmapped_records_all = df_qa[df_qa['任务ID'].isna()].copy()
unmapped_records_approved = df_qa_approved[df_qa_approved['任务ID'].isna()].copy()

# 先把任务描述strip后的结果加一列
unmapped_records_all['任务描述_stripped'] = unmapped_records_all['任务描述'].astype(str).str.strip()
unmapped_records_approved['任务描述_stripped'] = unmapped_records_approved['任务描述'].astype(str).str.strip()

# 按strip后的任务描述分组统计
unmapped_tasks_all = unmapped_records_all.groupby('任务描述_stripped')['原始上送时长'].sum().reset_index()
unmapped_tasks_invalid = unmapped_records_approved.groupby('任务描述_stripped')['无效时长'].sum().reset_index()
unmapped_tasks_count = unmapped_records_approved.groupby('任务描述_stripped').size().reset_index(name='记录数')

unmapped_list = []
for _, row in unmapped_tasks_all.iterrows():
    task_name = str(row['任务描述_stripped']).strip()
    if task_name == 'nan' or task_name == '':
        continue
    
    # 原始上送时长用全部记录
    total_duration = row['原始上送时长']
    
    # 无效时长和记录数用已审批记录
    invalid_row = unmapped_tasks_invalid[unmapped_tasks_invalid['任务描述_stripped'] == task_name]
    invalid_duration = invalid_row['无效时长'].values[0] if len(invalid_row) > 0 else 0
    
    count_row = unmapped_tasks_count[unmapped_tasks_count['任务描述_stripped'] == task_name]
    record_count = count_row['记录数'].values[0] if len(count_row) > 0 else 0
    
    valid_duration = total_duration - invalid_duration
    
    unmapped_list.append({
        '任务ID': '',  # 未映射的任务ID留空
        '中文名': task_name,
        '英文名': '',
        '记录数': record_count,
        '原始上送时长(分钟)': round(total_duration, 2),
        '原始上送时长(小时)': round(total_duration / 60, 2),
        '有效时长总和(分钟)': round(valid_duration, 2),
        '有效时长总和(小时)': round(valid_duration / 60, 2),
        '状态': '未映射',
        '来源': 'QA表-未映射'
    })

stats_df['来源'] = '任务ID表'
unmapped_df = pd.DataFrame(unmapped_list)

# 未映射任务按记录数降序排列
unmapped_df = unmapped_df.sort_values('记录数', ascending=False).reset_index(drop=True)

# 合并已映射和未映射的任务
full_stats_df = pd.concat([stats_df, unmapped_df], ignore_index=True)
full_stats_df.insert(0, '序号', range(1, len(full_stats_df) + 1))

# 汇总（直接从 full_stats_df 计算）
collected_count = len(full_stats_df[(full_stats_df['记录数'] > 0)])
uncollected_count = len(full_stats_df[(full_stats_df['记录数'] == 0) & (full_stats_df['任务ID'] != 'nullID') & (full_stats_df['来源'] == '任务ID表')])

# 添加汇总行
total_records = full_stats_df['记录数'].sum()
total_duration = full_stats_df['原始上送时长(分钟)'].sum()
total_valid = full_stats_df['有效时长总和(分钟)'].sum()

summary_row = {
    '序号': '',
    '任务ID': '汇总',
    '中文名': '',
    '英文名': '',
    '记录数': int(total_records),
    '原始上送时长(分钟)': round(total_duration, 2),
    '原始上送时长(小时)': round(total_duration / 60, 2),
    '有效时长总和(分钟)': round(total_valid, 2),
    '有效时长总和(小时)': round(total_valid / 60, 2),
    '状态': '',
    '来源': ''
}
full_stats_df = pd.concat([full_stats_df, pd.DataFrame([summary_row])], ignore_index=True)

print('=' * 80)
print('任务完成情况统计表')
print('=' * 80)
print('任务ID表总任务数:', len(stats_df))
print('已采集任务数:', collected_count)
print('未采集任务数 (不含nullID):', uncollected_count)
print('总记录数: {:.0f}'.format(total_records))
print('原始上送时长总和: {:.2f} ({:.2f}小时)'.format(total_duration, total_duration/60))
print('有效时长总和: {:.2f} ({:.2f}小时)'.format(total_valid, total_valid/60))
print('=' * 80)

# 保存完整统计表
output_stats = f'{BASE_PATH}\\02_output\\任务完成情况统计.csv'
full_stats_df.to_csv(output_stats, index=False, encoding='utf-8-sig')
print(f'完整统计表已保存: {output_stats}')

# 保存未采集清单
uncollected = stats_df[(stats_df['记录数'] == 0) & (stats_df['任务ID'] != 'nullID')][['任务ID', '中文名', '英文名']]
output_uncollected = f'{BASE_PATH}\\02_output\\未采集任务清单.csv'
uncollected.to_csv(output_uncollected, index=False, encoding='utf-8-sig')
print(f'未采集清单已保存: {output_uncollected}')

print()
print('全部完成！')
