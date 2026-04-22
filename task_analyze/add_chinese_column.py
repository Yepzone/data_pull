import pandas as pd
import warnings
warnings.filterwarnings('ignore')

# 读取CSV文件
df = pd.read_csv('规模采集重启 - 2000hrs - 数据源表 (9).csv', low_memory=False)

# 按任务描述分组统计
task_stats = df.groupby('任务描述').agg({
    '原始上送时长': 'sum',
    'session_id': 'nunique'
}).reset_index()

# 重命名列
task_stats.columns = ['任务描述', '总时长(分钟)', '任务数量']

# 计算小时数
task_stats['总时长(小时)'] = (task_stats['总时长(分钟)'] / 60).round(2)

# 计算平均时长
task_stats['平均时长(分钟)'] = (task_stats['总时长(分钟)'] / task_stats['任务数量']).round(2)

# 保留两位小数
task_stats['总时长(分钟)'] = task_stats['总时长(分钟)'].round(2)

# 英文任务名称对应的中文翻译
english_to_chinese = {
    'Assemble the toy': '组装玩具',
    'Change the pillowcase': '更换枕套',
    'Clean the phone': '清洁手机',
    'Fold  shirts': '折叠衬衫',
    'Fold and organize socks': '折叠整理袜子',
    'Fold long pants': '折叠长裤',
    'Fold long-sleeve coats': '折叠长袖外套',
    'Fold long-sleeve pajamas': '折叠长袖睡衣',
    'Fold shirts': '折叠衬衫',
    'Fold shopping bags': '折叠购物袋',
    'Fold short-sleeve  T-shirts': '折叠短袖T恤',
    'Fold short-sleeve T-shirts': '折叠短袖T恤',
    'Fold skirts': '折叠裙子',
    'Fold summer shorts': '折叠夏季短裤',
    'Fold sweaters': '折叠毛衣',
    'Fold towels': '折叠毛巾',
    'Food sealing': '食品密封',
    'Measure the seasonings': '量取调料',
    'Organize business cards/membership cards/bank cards': '整理名片/会员卡/银行卡',
    'Organize cosmetic samples': '整理化妆品小样',
    'Organize earphones/data cables': '整理耳机线/数据线',
    'Organize the drawer': '整理抽屉',
    'Organize the nail clipper set': '整理指甲刀套装',
    'Packing and shipping parcels': '打包发货',
    'Polish jewelry': '擦拭首饰',
    'Repack buttons': '分装纽扣',
    'Repack cotton swabs / toothpicks': '分装棉签/牙签',
    'Replace the garbage bag': '更换垃圾袋',
    'Replace the refill fluid': '更换补充液',
    'Sort Lego/building block pieces': '分拣乐高/积木零件',
    'Sort clothes pegs for drying': '分拣晾晒衣物夹子',
    'Sort nuts/beans': '分类坚果/豆子',
    'Take apart the toy': '拆解玩具',
    'Unpack the package': '拆包裹',
    'Wipe small table ornaments': '擦拭桌面小摆件',
    'Wipe the comb': '擦拭梳子',
    'Wipe the sink': '擦拭水槽',
    'Wipe the watch': '擦拭手表',
    'Wipe the water cup': '擦拭水杯'
}

# 添加中文名称列（如果是英文则翻译，如果是中文则留空）
def get_chinese_name(task_name):
    # 检查是否包含英文字母
    if any(c.isalpha() and ord(c) < 128 for c in task_name):
        return english_to_chinese.get(task_name, '')
    return ''

task_stats['中文名称'] = task_stats['任务描述'].apply(get_chinese_name)

# 按总时长降序排序
task_stats = task_stats.sort_values('总时长(分钟)', ascending=False)

# 统计信息
print('=' * 120)
print('按任务类型统计录制总时长（英文任务已添加中文翻译列）')
print('=' * 120)
print(f'\n任务类型总数: {len(task_stats)}')
print(f'总录制时长: {task_stats["总时长(分钟)"].sum():.2f} 分钟 ({task_stats["总时长(小时)"].sum():.2f} 小时)')
print(f'总任务数: {task_stats["任务数量"].sum()}')

# 显示前50个任务类型的统计
print('\n' + '=' * 120)
print('前50个任务类型的录制时长统计（按总时长降序）')
print('=' * 120)
print(task_stats.head(50).to_string(index=False))

# 保存结果
task_stats.to_csv('任务类型时长统计_含中文.csv', index=False, encoding='utf-8-sig')
print('\n' + '=' * 120)
print('统计结果已保存到: 任务类型时长统计_含中文.csv')
print('=' * 120)
