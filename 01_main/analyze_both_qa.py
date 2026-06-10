import pandas as pd
import sys
sys.stdout.reconfigure(encoding='utf-8')

BASE_PATH = r'C:\Users\13443\Desktop\task_analyze'

# ============================================
# 读取任务ID表
# ============================================
df_id = pd.read_excel(f'{BASE_PATH}\\家庭任务设计 (4).xlsx')
df_id = df_id[['任务ID', '任务名称', '英文简称']].copy()
df_id.columns = ['任务ID', '中文名', '英文名']
df_id['中文名'] = df_id['中文名'].astype(str).str.strip()
df_id['英文名'] = df_id['英文名'].astype(str).str.strip()

cn_to_id = {}
for _, row in df_id.iterrows():
    if not pd.isna(row['中文名']) and str(row['中文名']).strip():
        cn_to_id[str(row['中文名']).strip()] = row['任务ID']

# 任务ID表中的标准任务数（有效任务ID）
id_order = [str(r['任务ID']).strip() for _, r in df_id.iterrows()
            if pd.notna(r['任务ID']) and str(r['任务ID']).strip() != '']
print(f"【任务ID表】标准任务数: {len(id_order)}")

# ============================================
# 与 generate_full_stats.py 完全一致的手动映射
# ============================================
manual_mapping = {
    # ---- 一、斜杠/空格格式差异 ----
    '分拣乐高/积木': '分拣乐高 / 积木零件',
    '分拣乐高/积木零件': '分拣乐高 / 积木零件',
    '分拣乐高 / 积木零件': '分拣乐高 / 积木零件',
    '分类坚果/豆子': '分拣坚果/豆子',
    '分类棋子类': '分拣棋子',
    '分装棉签/牙签': '分装棉签 / 牙签',
    '分装棉签 / 牙签': '分装棉签 / 牙签',
    '叠围巾/丝巾': '叠围巾 / 丝巾',
    '叠连衣裙/长裙': '叠连衣裙 / 长裙',
    '扑克扇形整理发牌': '扑克发牌扇形整理',
    '扑克花色大小排序': '扑克花色数字排序',
    '把叠好的星星放入罐子': '折星星入罐',
    '折星星入罐': '折星星入罐',
    '整理名片/会员卡/银行卡': '整理卡片入卡包',
    '整理耳机线/数据线': '整理线材充电头',
    '叠毛衣/针织衫': '叠毛衣 / 针织衫',
    '叠毛衣 / 针织衫': '叠毛衣 / 针织衫',
    '叠夏季短裤': '叠夏装短裤',
    '叠短裤': '叠夏装短裤',
    '洗牌整理uno卡': 'uno牌洗牌理牌',
    '整理回形针/长尾夹': '整理回形针/长尾夹',
    '分装纽扣': '分装纽扣',
    '拼七巧板': '拼七巧板',
    '叠长袖睡衣及睡裤': '叠长袖睡衣睡裤',
    '书本收纳': '书本收纳整理',
    '整理零食、调料或玩具': '整理玩具',
    '整理碗筷': '厨卫餐具清洁整理',
    '用抹布擦拭碗盘': '厨卫餐具清洁整理',
    '擦拭碗盘': '厨卫餐具清洁整理',
    '擦拭珠宝': '擦拭首饰',
    '分装收纳袋': '分装保鲜袋',
    '匹配并组装螺丝螺母': '螺丝螺母配对组装',
    '取用调料': '量取调料',
    '叠外套': '叠长袖秋冬外套',
    '叠层厚长袖秋冬外套': '叠长袖秋冬外套',
    '叠衬衫': '叠衬衣',
    '叠袜子': '整理袜子',
    '叠长袖睡衣': '叠长袖睡衣睡裤',
    '收拾洗漱用品': '整理洗漱用品',
    '整理皮带': '整理腰带',
    '活页夹内页': '活页本装内芯',
    '清洁键盘': '清理键盘',
    '清洁鼠标和鼠标垫': '清理鼠标与鼠标垫',
    '电池安装': '电池更换',
    '电池更换': '电池更换',
    '积木分类与收纳': '积木分类收纳',
    '系蝴蝶结': '丝带打蝴蝶结',
    '组装简易家具': '简易家具组装',
    '装订试卷': '装试卷',
    '装试卷': '装试卷',
    '食品密封': '食品封口',
    '水果拼盘': '水果摆盘',
    '变形金刚组装': '变形金刚拼装',
    '模型组装(乐高/高达)': '模型拼装（乐高/高达）',
    '包装水果': '水果摆盘',
    '整理充电线头': '整理线材充电头',
    '滑动笔袋收纳': '滑动笔盒收纳',
    '叠短袖T恤': '叠短袖夏装 T 恤',
    '叠短袖': '叠短袖夏装 T 恤',
    '叠裙子': '叠连衣裙 / 长裙',
    '折叠购物袋': '折叠购物袋',
    '整理折叠伞': '整理折叠伞',
    '袜子配对折叠': '整理袜子',
    '给球充气': '给球打气',
    '给球打气': '给球打气',
    '盛汤入碗': '盛汤分碗',
    '清洁风扇': '清理风扇',
    '粘毛球': '去毛球',
    '去毛球': '去毛球',
    '包书皮': '包书皮',
    '清洁眼镜': '清洁眼镜',
    '拆包裹': '拆包裹',
    '更换枕套': '更换枕套',
    '做纸风车': '制作纸风车',
    '制作香囊': '制作香囊',
    '编中国结': '编中国结',
    '拼鲁班锁': '拼鲁班锁',
    '拼拼图': '拼拼图',
    '卷瑜伽垫': '卷瑜伽垫',
    '钥匙开锁上锁': '钥匙开锁关锁',
    '麻将花色排序': '麻将花色排序',
    '穿袜子': '穿袜子',
    '穿裤子': '穿裤子',
    '丝绸手帕熨烫': '丝绸手帕熨烫',
    '棉质衣物熨烫': '棉质衣物熨烫',
    '量取调料': '量取调料',
    '削铅笔': '削铅笔',
    '削美术铅笔': '削美术铅笔',
    '解开打结的粗线': '解开打结的粗线',
    '整理找零钱抽屉': '整理零钱收银箱',
    '扭铁丝艺术品': '扭铁丝艺术品',
    '扭扭线艺术品': '扭铁丝艺术品',
    '做流苏装饰': '做流苏挂饰',
    '缠绕装饰环': '缠绕装饰环',
    '抽纸盒换抽纸': '抽纸盒换抽纸',
    '替换纸巾盒中的纸巾': '抽纸盒换抽纸',
    '整理文件': '整理文件',
    '零食收纳': '零食收纳',
    '收拾桌面': '收拾桌面',
    '衣物及内衣晾晒': '衣物内衣晾晒',
    '更换垃圾袋': '更换垃圾袋',
    '更换补充液': '更换补充液',
    # ---- 四、标记为None（无对应任务） ----
    '买瓜子': None,
    '买菜': None,
    '客房打扫': None,
    '擦拭冷藏柜': None,
    '擦拭推车': None,
    '擦拭水槽': None,
    '擦拭货架': None,
    '擦拭铁盆': None,
    '整理蔬菜': None,
    '整理货品': None,
    '整理货物': None,
    '未指定任务': None,
    '水壶喷灌蔬菜': None,
    '货物上架': None,
    '叠衣服': '叠衣服',  # 折叠类，映射到FOLD_GROUP
    # ---- 五、英文任务名映射 ----
    'fold towels': '叠毛巾',
    'put together a tangram': '拼七巧板',
    'repack cotton swabs / toothpicks': '分装棉签 / 牙签',
    'polish jewelry': '擦拭首饰',
    'sort the chess pieces': '分拣棋子',
    'organize belts': '整理腰带',
    'fold thousand paper cranes': '折千纸鹤',
    'fold shirts': '叠衬衣',
    'fold summer shorts': '叠夏装短裤',
    'fold short-sleeve t-shirts': '叠短袖夏装 T 恤',
    'fold long pants': '叠长裤',
    'fold paper airplane': '折纸飞机',
    'fold paper boat': '折纸船',
    'wipe the watch': '擦拭手表',
    'wipe the water cup': '擦拭水杯',
    'wipe the sink': None,
    'wipe the comb': '擦拭首饰',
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
    'replace the light bulb': '换灯泡',
    'replace the garbage bag': '更换垃圾袋',
    'replace the refill fluid': '更换补充液',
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
    'repack buttons': '分装纽扣',
    'organize the change cash drawer': '整理零钱收银箱',
    'change the pillowcase': '更换枕套',
    '擦拭梳子': '擦拭首饰',
    '整理药品': '药箱收纳',
    '叠短袖T恤': '叠短袖夏装 T 恤',
    '叠短袖': '叠短袖夏装 T 恤',
    '叠短裤': '叠夏装短裤',
    '替换卷纸架上的卷纸': '卷纸架换卷纸',
    '打包邮寄包裹': '邮寄包裹打包',
    'loose-leaf binder insert': '活页本装内芯',
    'portioning storage bags': '分装保鲜袋',
    '钻头更换及复位': '批头换装归位',
    'kitchen and bathroom utensils cleaning and tidying': '厨卫餐具清洁整理',
}

# 折叠类QA名称（合并到叠衣服）
fold_qa_names_set = {'叠衣服'}

def normalize(name):
    if pd.isna(name):
        return None
    name = str(name).strip()
    if not name or name == 'nan':
        return None
    name = name.replace(' / ', '/').replace('\\', '/')
    name = ' '.join(name.split())
    return name

def classify_task(qa_name):
    if pd.isna(qa_name):
        return 'blank', None

    raw = str(qa_name).strip()
    if not raw or raw == 'nan':
        return 'blank', None

    norm = normalize(qa_name)
    lower = norm.lower() if norm else ''

    manual_map_lower = {k.lower(): v for k, v in manual_mapping.items()}

    # 1. 折叠类
    if lower in fold_qa_names_set or raw in fold_qa_names_set:
        return 'mapped', 'FOLD_GROUP'

    # 2. 手动映射
    if lower in manual_map_lower:
        mapped = manual_map_lower[lower]
        if mapped and mapped in cn_to_id:
            return 'mapped', cn_to_id[mapped]
        elif mapped is None:
            return 'unmapped', raw

    # 3. 直接精确匹配
    if norm in cn_to_id:
        return 'mapped', cn_to_id[norm]

    return 'unmapped', raw


def analyze_qa(name, path, encoding='gbk'):
    print(f'\n{"="*60}')
    print(f'分析: {name} ({path})')
    print(f'{"="*60}')

    df = pd.read_csv(path, encoding=encoding, low_memory=False)

    # 任务描述列可能叫"任务描述"或别的
    task_col = None
    for col in ['任务描述', 'task_info', '任务池ID']:
        if col in df.columns:
            task_col = col
            break

    if task_col is None:
        print(f'  未找到任务描述列，可用列: {list(df.columns)}')
        return

    # 对于v2.5-QA，task_info是JSON字符串，从中提取task_name
    if task_col == 'task_info':
        import json
        def extract_task_name(val):
            if pd.isna(val):
                return None
            try:
                info = json.loads(val)
                return info.get('task_name')
            except:
                return str(val).strip() if not pd.isna(val) else None
        df['_task_name'] = df[task_col].apply(extract_task_name)
        task_series = df['_task_name']
    else:
        task_series = df[task_col]

    # 去重统计
    all_tasks_raw = task_series.unique()
    valid_tasks_raw = [t for t in all_tasks_raw if not pd.isna(t) and str(t).strip() and str(t).strip() != 'nan']
    total_unique_tasks = len(valid_tasks_raw)

    # 分类
    mapped_tasks = []
    unmapped_tasks = []
    blank_count = 0

    for t in valid_tasks_raw:
        status, _ = classify_task(t)
        if status == 'mapped':
            mapped_tasks.append(t)
        elif status == 'unmapped':
            unmapped_tasks.append(t)
        else:
            blank_count += 1

    print(f'\n  【任务统计】')
    print(f'  总行数: {len(df)}')
    print(f'  去重后任务描述数量: {total_unique_tasks}')
    print(f'  可映射到任务ID表的任务: {len(mapped_tasks)}')
    print(f'  无法映射（任务名称存在）: {len(unmapped_tasks)}')
    print(f'  空白/空值任务名: {blank_count}')

    print(f'\n  【已映射任务列表】({len(mapped_tasks)}个)')
    for i, t in enumerate(sorted(mapped_tasks), 1):
        _, mapped_id = classify_task(t)
        target = mapped_id if mapped_id else '(折叠类)'
        print(f'    {i:3d}. {t}  ->  {target}')

    print(f'\n  【未映射任务列表】({len(unmapped_tasks)}个)')
    for i, t in enumerate(sorted(unmapped_tasks), 1):
        print(f'    {i:3d}. {t}')

    return {
        '表名': name,
        '总行数': len(df),
        '去重任务数': total_unique_tasks,
        '已映射任务数': len(mapped_tasks),
        '未映射任务数': len(unmapped_tasks),
        '空白任务数': blank_count,
        '已映射任务': sorted(mapped_tasks),
        '未映射任务': sorted(unmapped_tasks),
    }


# ============================================
# 分析两张表
# ============================================
result_qa = analyze_qa('QA.csv', f'{BASE_PATH}\\QA.csv', encoding='gbk')
result_v25 = analyze_qa('v2.5-QA.csv', f'{BASE_PATH}\\v2.5-QA.csv', encoding='utf-8')

# ============================================
# 汇总对比
# ============================================
print(f'\n\n{"="*60}')
print('【两张表汇总对比】')
print(f'{"="*60}')
print(f'{"项目":<20} {"QA.csv":>12} {"v2.5-QA.csv":>15}')
print(f'{"-"*50}')
print(f'{"总行数":<20} {result_qa["总行数"]:>12,} {result_v25["总行数"]:>15,}')
print(f'{"去重任务描述数":<20} {result_qa["去重任务数"]:>12} {result_v25["去重任务数"]:>15}')
print(f'{"已映射任务数":<20} {result_qa["已映射任务数"]:>12} {result_v25["已映射任务数"]:>15}')
print(f'{"未映射任务数":<20} {result_qa["未映射任务数"]:>12} {result_v25["未映射任务数"]:>15}')
print(f'{"空白任务名":<20} {result_qa["空白任务数"]:>12} {result_v25["空白任务数"]:>15}')
