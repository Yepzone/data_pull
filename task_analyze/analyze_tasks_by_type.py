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
task_stats['总时长(小时)'] = task_stats['总时长(分钟)'] / 60

# 计算平均时长
task_stats['平均时长(分钟)'] = task_stats['总时长(分钟)'] / task_stats['任务数量']

# 按总时长降序排序
task_stats = task_stats.sort_values('总时长(分钟)', ascending=False)

# 统计信息
print('=' * 100)
print('按任务类型统计录制总时长')
print('=' * 100)
print(f'\n任务类型总数: {len(task_stats)}')
print(f'总录制时长: {task_stats["总时长(分钟)"].sum():.2f} 分钟 ({task_stats["总时长(小时)"].sum():.2f} 小时)')
print(f'总任务数: {task_stats["任务数量"].sum()}')

# 显示所有任务类型的统计
print('\n' + '=' * 100)
print('所有任务类型的录制时长统计（按总时长降序）')
print('=' * 100)
print(task_stats.to_string(index=False))

# 保存结果
task_stats.to_csv('任务类型时长统计.csv', index=False, encoding='utf-8-sig')
print('\n' + '=' * 100)
print('统计结果已保存到: 任务类型时长统计.csv')
print('=' * 100)
