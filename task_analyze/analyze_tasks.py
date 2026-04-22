import pandas as pd
import warnings
warnings.filterwarnings('ignore')

# 读取CSV文件
df = pd.read_csv('规模采集重启 - 2000hrs - 数据源表 (9).csv', low_memory=False)

# 按session_id分组，计算每个任务的总时长
task_duration = df.groupby('session_id').agg({
    '原始上送时长': 'sum',
    '任务描述': 'first',
    '设备ID': 'first',
    '采集日期': 'first'
}).reset_index()

# 重命名列
task_duration.columns = ['Session ID', '总时长(分钟)', '任务描述', '设备ID', '采集日期']

# 按总时长降序排序
task_duration = task_duration.sort_values('总时长(分钟)', ascending=False)

# 统计信息
print('=' * 80)
print('每个任务录制的总时长统计')
print('=' * 80)
print(f'\n总任务数: {len(task_duration)}')
print(f'总录制时长: {task_duration["总时长(分钟)"].sum():.2f} 分钟 ({task_duration["总时长(分钟)"].sum()/60:.2f} 小时)')
print(f'平均每个任务时长: {task_duration["总时长(分钟)"].mean():.2f} 分钟')
print(f'最长任务时长: {task_duration["总时长(分钟)"].max():.2f} 分钟')
print(f'最短任务时长: {task_duration["总时长(分钟)"].min():.2f} 分钟')

# 按任务描述分组统计
print('\n' + '=' * 80)
print('按任务类型统计')
print('=' * 80)
task_type_stats = task_duration.groupby('任务描述').agg({
    '总时长(分钟)': ['count', 'sum', 'mean', 'min', 'max']
}).round(2)
print(task_type_stats.to_string())

# 显示前30个最长的任务
print('\n' + '=' * 80)
print('前30个最长的任务')
print('=' * 80)
print(task_duration.head(30).to_string(index=False))

# 保存完整结果到CSV
task_duration.to_csv('任务时长分析结果.csv', index=False, encoding='utf-8-sig')
print('\n' + '=' * 80)
print('完整分析结果已保存到: 任务时长分析结果.csv')
print('=' * 80)
