import dash
from dash import dcc, html, Input, Output, callback, ALL, MATCH
import dash_echarts
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import base64
import json

# Генерация тестовых данных
np.random.seed(42)
random.seed(42)

# Данные для существующей вкладки
employees = [
    'Иванов А.И.', 'Петрова С.В.', 'Сидоров Д.К.', 'Козлова М.П.', 
    'Васильев Р.Н.', 'Николаева Т.С.', 'Федоров П.М.', 'Орлова Е.В.',
    'Смирнов А.С.', 'Павлова О.Л.', 'Лебедев М.К.', 'Новикова И.П.',
    'Морозов Д.В.', 'Волкова Е.С.', 'Алексеев П.Н.', 'Зайцева Т.М.',
    'Егоров С.К.', 'Макарова А.В.', 'Кузнецов Р.П.', 'Семенова Л.Д.'
]

operation_types = [
    'Комплектация', 'Приемка', 'Упаковка', 'Отгрузка', 'Инвентаризация',
    'Сортировка', 'Маркировка', 'Контроль качества', 'Паллетирование',
    'Переупаковка', 'Возвраты', 'Кросс-докинг', 'Комиссионирование',
    'Утилизация', 'Ревизия'
]

# Категории штрафов для новой вкладки
fine_categories = [
    'Опоздание на работу',
    'Нарушение техники безопасности',
    'Порча товара',
    'Неправильная комплектация',
    'Опоздание с отгрузкой',
    'Нарушение дисциплины',
    'Несоблюдение стандартов качества',
    'Потеря документации'
]

# Данные по производительности
performance_data = []
employee_operations_detail = {}
employee_analytics_data = {}

# Генерация времени первой операции для сотрудников
employee_first_op_times = {}
for emp in employees:
    # Случайное время первой операции между 8:00 и 10:00
    hour = random.randint(8, 10)
    minute = random.randint(0, 59)
    employee_first_op_times[emp] = f"{hour:02d}:{minute:02d}"

for emp in employees:
    total_ops = random.randint(400, 800)
    avg_time = round(random.uniform(1.2, 3.5), 1)
    earnings = random.randint(18000, 35000)
    
    ops_by_type = {}
    base_distribution = []
    for i in range(len(operation_types)):
        weight = random.uniform(0.5, 2.0)
        base_distribution.append(weight)
    
    total_weight = sum(base_distribution)
    remaining_ops = total_ops
    
    for i, op_type in enumerate(operation_types[:-1]):
        share = base_distribution[i] / total_weight
        ops_count = int(total_ops * share)
        min_ops = 10
        max_ops = remaining_ops - (len(operation_types) - i - 1) * min_ops
        if max_ops < min_ops:
            ops_count = min_ops
        else:
            ops_count = max(min_ops, min(ops_count, max_ops))
        ops_by_type[op_type] = ops_count
        remaining_ops -= ops_count
    
    ops_by_type[operation_types[-1]] = max(10, remaining_ops)
    employee_operations_detail[emp] = ops_by_type
    
    total_work_time = random.randint(480, 600)
    idle_time = random.randint(30, 120)
    active_time = total_work_time - idle_time
    
    time_intervals = {
        '5-10 мин': random.randint(50, 150),
        '10-30 мин': random.randint(30, 100),
        '30-60 мин': random.randint(10, 40),
        '>1 часа': random.randint(5, 20)
    }
    
    orders_completed = random.randint(80, 200)
    
    operations_stats = []
    for op_type, count in ops_by_type.items():
        avg_op_time = round(random.uniform(0.5, 5.0), 1)
        total_op_time = round(count * avg_op_time, 1)
        operations_stats.append({
            'type': op_type,
            'count': count,
            'avg_time': avg_op_time,
            'total_time': total_op_time
        })
    
    order_type_counts = {
        'Ювелс:Клиент': random.randint(30, 100),
        'Филиал': random.randint(20, 80)
    }
    
    employee_analytics_data[emp] = {
        'total_work_time': total_work_time,
        'idle_time': idle_time,
        'active_time': active_time,
        'time_intervals': time_intervals,
        'orders_completed': orders_completed,
        'operations_stats': operations_stats,
        'order_type_counts': order_type_counts,
        'first_op_time': employee_first_op_times[emp]
    }
    
    actual_total_ops = sum(ops_by_type.values())
    performance_data.append({
        'Сотрудник': emp,
        'Общее_кол_операций': actual_total_ops,
        'Ср_время_на_операцию': avg_time,
        'Заработок': earnings,
        'Время_первой_операции': employee_first_op_times[emp]
    })

df_performance = pd.DataFrame(performance_data)
df_sorted_by_ops = df_performance.sort_values('Общее_кол_операций', ascending=False)
top_5_best = df_sorted_by_ops.head(5)
top_5_worst = df_sorted_by_ops.tail(5)

months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
order_accuracy = [random.randint(85, 98) for _ in range(12)]
inventory_accuracy = [round(random.uniform(95.0, 99.5), 1) for _ in range(12)]

# Дни недели для отображения
days_of_week = ['Пн', 'Вт', 'Ср', 'Чт', 'Пт', 'Сб', 'Вс']
months_ru = ['Янв', 'Фев', 'Мар', 'Апр', 'Май', 'Июн', 'Июл', 'Авг', 'Сен', 'Окт', 'Ноя', 'Дек']

# Данные для вкладки "Своевременность"
def generate_arrival_data(period_type='week'):
    """Генерация данных по приходам для различных периодов"""
    data = []
    
    if period_type == 'day':
        for hour in range(24):
            timely = random.randint(5, 20)
            delayed = random.randint(0, 5)
            data.append({
                'period': f'{hour:02d}:00',
                'Своевременно': timely,
                'Просрочено': delayed,
                'total': timely + delayed
            })
    
    elif period_type == 'week':
        for i in range(7):
            timely = random.randint(30, 80)
            delayed = random.randint(2, 15)
            data.append({
                'period': days_of_week[i],
                'Своевременно': timely,
                'Просрочено': delayed,
                'total': timely + delayed
            })
    
    elif period_type == 'month':
        for day in range(1, 31):
            timely = random.randint(10, 50)
            delayed = random.randint(1, 8)
            data.append({
                'period': str(day),
                'Своевременно': timely,
                'Просрочено': delayed,
                'total': timely + delayed
            })
    
    elif period_type == 'quarter':
        for week in range(1, 13):
            timely = random.randint(60, 180)
            delayed = random.randint(5, 25)
            data.append({
                'period': f'Нед {week}',
                'Своевременно': timely,
                'Просрочено': delayed,
                'total': timely + delayed
            })
    
    elif period_type == 'year':
        for i in range(12):
            timely = random.randint(200, 500)
            delayed = random.randint(10, 50)
            data.append({
                'period': months_ru[i],
                'Своевременно': timely,
                'Просрочено': delayed,
                'total': timely + delayed
            })
    
    return data

def generate_order_data(period_type='day'):
    """Генерация данных по заказам для различных периодов"""
    data = {'Ювелс': [], 'Клиент': [], 'Филиал': []}
    
    for order_type in ['Ювелс', 'Клиент', 'Филиал']:
        if period_type == 'day':
            for hour in range(24):
                timely = random.randint(2, 10)
                delayed = random.randint(0, 3)
                data[order_type].append({
                    'period': f'{hour:02d}:00',
                    'Своевременно': timely,
                    'Просрочено': delayed,
                    'total': timely + delayed
                })
        
        elif period_type == 'week':
            for i in range(7):
                timely = random.randint(15, 40)
                delayed = random.randint(1, 8)
                data[order_type].append({
                    'period': days_of_week[i],
                    'Своевременно': timely,
                    'Просрочено': delayed,
                    'total': timely + delayed
                })
        
        elif period_type == 'month':
            for day in range(1, 31):
                timely = random.randint(5, 20)
                delayed = random.randint(0, 5)
                data[order_type].append({
                    'period': str(day),
                    'Своевременно': timely,
                    'Просрочено': delayed,
                    'total': timely + delayed
                })
        
        elif period_type == 'quarter':
            for week in range(1, 13):
                timely = random.randint(20, 60)
                delayed = random.randint(2, 12)
                data[order_type].append({
                    'period': f'Нед {week}',
                    'Своевременно': timely,
                    'Просрочено': delayed,
                    'total': timely + delayed
                })
        
        elif period_type == 'year':
            for i in range(12):
                timely = random.randint(80, 200)
                delayed = random.randint(5, 30)
                data[order_type].append({
                    'period': months_ru[i],
                    'Своевременно': timely,
                    'Просрочено': delayed,
                    'total': timely + delayed
                })
    
    return data

# Данные для вкладки "Сравнение смен"
def generate_shift_comparison_data():
    """Генерация данных для сравнения смен с релевантными метриками"""
    shifts = ['Смена A (8:00-16:00)', 'Смена B (16:00-24:00)', 'Смена C (00:00-8:00)']
    
    # Релевантные метрики для сравнения смен на складе
    metrics_data = {
        'Смена A (8:00-16:00)': {
            'Средняя выработка на сотрудника (опер/час)': round(random.uniform(8.5, 12.5), 1),
            'Процент выполнения плана (%)': random.randint(95, 105),
            'Точность комплектации (%)': round(random.uniform(98.5, 99.8), 1),
            'Среднее время отбора заказа (мин)': round(random.uniform(15, 25), 1),
            'Процент брака (%)': round(random.uniform(0.1, 0.5), 1),
            'Коэффициент использования оборудования (%)': random.randint(85, 95),
            'Показатель безопасности (дней без происшествий)': random.randint(30, 120),
            'Удовлетворенность клиентов (%)': random.randint(92, 98),
            'Эффективность использования площади (%)': random.randint(75, 90),
            'Средняя загрузка сотрудника (%)': random.randint(85, 95)
        },
        'Смена B (16:00-24:00)': {
            'Средняя выработка на сотрудника (опер/час)': round(random.uniform(7.5, 10.5), 1),
            'Процент выполнения плана (%)': random.randint(88, 98),
            'Точность комплектации (%)': round(random.uniform(97.5, 99.0), 1),
            'Среднее время отбора заказа (мин)': round(random.uniform(18, 28), 1),
            'Процент брака (%)': round(random.uniform(0.3, 0.8), 1),
            'Коэффициент использования оборудования (%)': random.randint(80, 90),
            'Показатель безопасности (дней без происшествий)': random.randint(20, 90),
            'Удовлетворенность клиентов (%)': random.randint(88, 94),
            'Эффективность использования площади (%)': random.randint(70, 85),
            'Средняя загрузка сотрудника (%)': random.randint(78, 88)
        },
        'Смена C (00:00-8:00)': {
            'Средняя выработка на сотрудника (опер/час)': round(random.uniform(6.5, 9.0), 1),
            'Процент выполнения плана (%)': random.randint(82, 92),
            'Точность комплектации (%)': round(random.uniform(96.5, 98.5), 1),
            'Среднее время отбора заказа (мин)': round(random.uniform(20, 32), 1),
            'Процент брака (%)': round(random.uniform(0.5, 1.2), 1),
            'Коэффициент использования оборудования (%)': random.randint(75, 85),
            'Показатель безопасности (дней без происшествий)': random.randint(15, 60),
            'Удовлетворенность клиентов (%)': random.randint(85, 91),
            'Эффективность использования площади (%)': random.randint(65, 80),
            'Средняя загрузка сотрудника (%)': random.randint(72, 82)
        }
    }
    
    # Данные по часам для графиков производительности
    hourly_data = {}
    for shift in shifts:
        hourly_data[shift] = []
        base_productivity = 8.0 if 'A' in shift else 7.0 if 'B' in shift else 6.0
        
        for hour in range(8):
            # Реалистичное изменение производительности в течение смены
            if hour < 2:
                productivity = base_productivity * random.uniform(0.9, 1.1)  # Начало смены
            elif hour < 5:
                productivity = base_productivity * random.uniform(1.1, 1.3) # Пик производительности
            else:
                productivity = base_productivity * random.uniform(0.8, 1.0)  # Конец смены
            
            operations_per_hour = int(productivity * random.uniform(0.9, 1.1) * 10)
            
            hourly_data[shift].append({
                'hour': f'Час {hour+1}',
                'productivity': round(productivity * 10, 1),  # Нормированная производительность
                'operations': operations_per_hour,
                'accuracy': random.randint(95, 99) if 'A' in shift else random.randint(92, 97) if 'B' in shift else random.randint(90, 95)
            })
    
    return {
        'metrics': metrics_data,
        'hourly_data': hourly_data,
        'shifts': shifts
    }

# Функция для определения типа периода на основе выбранного диапазона дат
def get_period_type(start_date, end_date):
    """Определяет тип периода на основе выбранного диапазона дат"""
    if isinstance(start_date, str):
        start_date = datetime.strptime(start_date[:10], '%Y-%m-%d')
    if isinstance(end_date, str):
        end_date = datetime.strptime(end_date[:10], '%Y-%m-%d')
    
    delta_days = (end_date - start_date).days + 1
    
    if delta_days == 1:
        return 'day'
    elif 2 <= delta_days <= 7:
        return 'week'
    elif 8 <= delta_days <= 31:
        return 'month'
    elif 32 <= delta_days <= 93:
        return 'quarter'
    else:
        return 'year'

# Функции для ECharts
def create_time_distribution_pie_echarts(active_time, idle_time):
    return {
        "tooltip": {"trigger": "item", "formatter": "{b}: {d}%"},
        "series": [{
            "name": "Распределение времени",
            "type": "pie",
            "radius": ["40%", "70%"],
            "center": ["50%", "50%"],
            "data": [
                {"value": active_time, "name": "Активная работа", "itemStyle": {"color": {"type": "linear", "colorStops": [{"offset": 0, "color": "#0D2B4F"}, {"offset": 1, "color": "#1976D2"}]}}},
                {"value": idle_time, "name": "Простой", "itemStyle": {"color": {"type": "linear", "colorStops": [{"offset": 0, "color": "#B71C1C"}, {"offset": 1, "color": "#F44336"}]}}}
            ],
            "label": {"show": True, "formatter": "{b}: {d}%"},
            "animationDuration": 1000
        }]
    }

def create_time_intervals_bar_echarts(time_intervals):
    interval_order = ['5-10 мин', '10-30 мин', '30-60 мин', '>1 часа']
    colors = ['#4CAF50', '#2196F3', '#FF9800', '#F44336']
    data = [time_intervals.get(k, 0) for k in interval_order]
    return {
        "tooltip": {"trigger": "item", "formatter": "{b}: {c}"},
        "xAxis": {"type": "category", "data": interval_order},
        "yAxis": {"type": "value", "name": "Количество операций"},
        "series": [{
            "type": "bar",
            "data": [{"value": v, "itemStyle": {"color": c}} for v, c in zip(data, colors)],
            "label": {"show": True, "position": "top"}
        }],
        "animationDuration": 600
    }

def create_order_types_bar_echarts(order_type_counts):
    types = ['Ювелс:Клиент', 'Филиал']
    colors = ['#4CAF50', '#2196F3']
    data = [order_type_counts.get(t, 0) for t in types]
    return {
        "tooltip": {"trigger": "item", "formatter": "{b}: {c}"},
        "xAxis": {"type": "category", "data": types},
        "yAxis": {"type": "value", "name": "Количество заказов"},
        "series": [{
            "type": "bar",
            "data": [{"value": v, "itemStyle": {"color": c}} for v, c in zip(data, colors)],
            "label": {"show": True, "position": "top"}
        }],
        "animationDuration": 600
    }

# Функции для вкладки "Штрафы"
def generate_fines_data(period_type='week'):
    """Генерация данных по штрафам для различных периодов"""
    fines_by_employee = {}
    
    for emp in employees:
        fines_by_employee[emp] = []
        num_fines = random.randint(0, 8)
        
        for _ in range(num_fines):
            category = random.choice(fine_categories)
            amount = random.randint(500, 5000)
            date = datetime.now() - timedelta(days=random.randint(0, 30))
            
            fines_by_employee[emp].append({
                'category': category,
                'amount': amount,
                'date': date.strftime('%Y-%m-%d')
            })
    
    # Сводные данные по сотрудникам
    summary_data = []
    for emp, fines in fines_by_employee.items():
        total_amount = sum(f['amount'] for f in fines)
        avg_fine = total_amount / len(fines) if fines else 0
        summary_data.append({
            'Сотрудник': emp,
            'Количество_штрафов': len(fines),
            'Сумма_штрафов': total_amount,
            'Средний_штраф': avg_fine,
            'Штрафы': fines
        })
    
    # Данные по категориям
    category_data = {}
    for category in fine_categories:
        category_fines = []
        for emp in employees:
            emp_fines = [f for f in fines_by_employee[emp] if f['category'] == category]
            category_fines.extend(emp_fines)
        
        category_data[category] = {
            'count': len(category_fines),
            'total_amount': sum(f['amount'] for f in category_fines),
            'average_amount': sum(f['amount'] for f in category_fines) / len(category_fines) if category_fines else 0
        }
    
    # Данные для KPI
    if summary_data:
        max_fines_employee = max(summary_data, key=lambda x: x['Количество_штрафов'])
        max_amount_employee = max(summary_data, key=lambda x: x['Сумма_штрафов'])
        total_fines = sum(item['Количество_штрафов'] for item in summary_data)
        total_amount = sum(item['Сумма_штрафов'] for item in summary_data)
        avg_fine_amount = total_amount / total_fines if total_fines > 0 else 0
    else:
        max_fines_employee = {'Сотрудник': 'Нет данных', 'Количество_штрафов': 0}
        max_amount_employee = {'Сотрудник': 'Нет данных', 'Сумма_штрафов': 0}
        total_fines = 0
        total_amount = 0
        avg_fine_amount = 0
    
    kpi_data = {
        'max_fines_employee': max_fines_employee['Сотрудник'],
        'max_fines_count': max_fines_employee['Количество_штрафов'],
        'max_amount_employee': max_amount_employee['Сотрудник'],
        'max_amount': max_amount_employee['Сумма_штрафов'],
        'total_fines': total_fines,
        'total_amount': total_amount,
        'avg_fine_amount': avg_fine_amount
    }
    
    return {
        'fines_by_employee': fines_by_employee,
        'summary_data': summary_data,
        'category_data': category_data,
        'kpi_data': kpi_data
    }

def create_fines_pie_chart(category_data):
    """Создает круговую диаграмму распределения штрафов по категориям"""
    data = []
    colors = [
        '#B71C1C', '#C62828', '#D32F2F', '#E53935', '#F44336',
        '#EF5350', '#E57373', '#EF9A9A', '#FFCDD2', '#FFEBEE'
    ]
    
    for i, (category, stats) in enumerate(category_data.items()):
        if stats['count'] > 0:
            data.append({
                "name": category,
                "value": stats['count'],
                "itemStyle": {"color": colors[i % len(colors)]}
            })
    
    return {
        "title": {
            "text": "Распределение штрафов по категориям",
            "left": "center",
            "textStyle": {
                "fontSize": 14,
                "fontWeight": "bold",
                "color": "#333"
            }
        },
        "tooltip": {
            "trigger": "item",
            "formatter": "{b}: {c} шт ({d}%)",
            "backgroundColor": "rgba(255,255,255,0.9)",
            "borderColor": "#ddd",
            "textStyle": {"color": "#333"}
        },
        "legend": {
            "orient": "vertical",
            "left": "left",
            "top": "center",
            "textStyle": {"fontSize": 9},
            "itemHeight": 8,
            "itemWidth": 8
        },
        "series": [{
            "name": "Штрафы по категориям",
            "type": "pie",
            "radius": ["40%", "70%"],
            "center": ["60%", "50%"],
            "avoidLabelOverlap": True,
            "itemStyle": {
                "borderRadius": 6,
                "borderColor": "#fff",
                "borderWidth": 2
            },
            "label": {
                "show": True,
                "formatter": "{b}: {d}%",
                "fontSize": 8
            },
            "emphasis": {
                "itemStyle": {
                    "shadowBlur": 10,
                    "shadowOffsetX": 0,
                    "shadowColor": "rgba(0, 0, 0, 0.5)"
                },
                "label": {
                    "show": True,
                    "fontSize": 10,
                    "fontWeight": "bold"
                }
            },
            "labelLine": {"show": True},
            "data": data,
            "animationType": "scale",
            "animationEasing": "elasticOut"
        }],
        "animationDuration": 1500,
        "animationEasing": "cubicInOut"
    }

def create_fines_amount_bar_chart(category_data):
    """Создает столбчатую диаграмму суммы штрафов по категориям"""
    categories = []
    amounts = []
    colors = [
        '#B71C1C', '#C62828', '#D32F2F', '#E53935', '#F44336',
        '#EF5350', '#E57373', '#EF9A9A', '#FFCDD2'
    ]
    
    for i, (category, stats) in enumerate(category_data.items()):
        if stats['total_amount'] > 0:
            categories.append(category)
            amounts.append({
                "value": stats['total_amount'],
                "itemStyle": {"color": colors[i % len(colors)]}
            })
    
    return {
        "title": {
            "text": "Сумма штрафов по категориям",
            "left": "center",
            "textStyle": {
                "fontSize": 14,
                "fontWeight": "bold",
                "color": "#333"
            }
        },
        "tooltip": {
            "trigger": "axis",
            "formatter": "{b}: {c} руб.",
            "backgroundColor": "rgba(255,255,255,0.9)",
            "borderColor": "#ddd",
            "textStyle": {"color": "#333"}
        },
        "xAxis": {
            "type": "category",
            "data": categories,
            "axisLine": {"show": True},
            "axisTick": {"show": True},
            "axisLabel": {
                "rotate": 45,
                "fontSize": 8,
                "interval": 0
            }
        },
        "yAxis": {
            "type": "value",
            "name": "Сумма, руб.",
            "axisLine": {"show": True},
            "axisTick": {"show": True},
            "splitLine": {"show": True, "lineStyle": {"color": "#f0f0f0"}},
            "axisLabel": {"formatter": "{value}", "fontSize": 9}
        },
        "series": [{
            "name": "Сумма штрафов",
            "type": "bar",
            "data": amounts,
            "label": {
                "show": True,
                "position": "top",
                "formatter": "{c} руб.",
                "fontSize": 8
            },
            "itemStyle": {
                "borderRadius": [4, 4, 0, 0]
            }
        }],
        "grid": {
            "left": "5%",
            "right": "5%",
            "bottom": "30%",
            "top": "20%",
            "containLabel": True
        },
        "animationDuration": 1000,
        "animationEasing": "cubicInOut"
    }

def create_employee_fines_chart(employee_data):
    """Создает круговую диаграмму штрафов сотрудника"""
    category_counts = {}
    category_amounts = {}
    
    for fine in employee_data['Штрафы']:
        category = fine['category']
        if category not in category_counts:
            category_counts[category] = 0
            category_amounts[category] = 0
        category_counts[category] += 1
        category_amounts[category] += fine['amount']
    
    data = []
    colors = [
        '#B71C1C', '#C62828', '#D32F2F', '#E53935', '#F44336',
        '#EF5350', '#E57373', '#EF9A9A', '#FFCDD2'
    ]
    
    for i, (category, count) in enumerate(category_counts.items()):
        amount = category_amounts[category]
        percentage = (count / employee_data['Количество_штрафов'] * 100) if employee_data['Количество_штрафов'] > 0 else 0
        
        data.append({
            "name": f"{category}",
            "value": count,
            "itemStyle": {"color": colors[i % len(colors)]},
            "amount": amount,
            "percentage": percentage
        })
    
    return {
        "title": {
            "text": f"Штрафы: {employee_data['Сотрудник']}",
            "left": "center",
            "textStyle": {
                "fontSize": 16,
                "fontWeight": "bold",
                "color": "#333"
            }
        },
        "tooltip": {
            "trigger": "item",
            "formatter": """function(params) {
                return params.name + '<br/>' +
                       'Количество: ' + params.value + ' шт<br/>' +
                       'Сумма: ' + params.data.amount.toLocaleString('ru-RU') + ' руб<br/>' +
                       'Процент: ' + params.data.percentage.toFixed(1) + '%';
            }""",
            "backgroundColor": "rgba(255,255,255,0.9)",
            "borderColor": "#ddd",
            "textStyle": {"color": "#333"}
        },
        "legend": {
            "orient": "vertical",
            "left": "left",
            "top": "center",
            "textStyle": {"fontSize": 10},
            "itemHeight": 8,
            "itemWidth": 8
        },
        "series": [{
            "name": "Штрафы сотрудника",
            "type": "pie",
            "radius": ["40%", "70%"],
            "center": ["60%", "50%"],
            "avoidLabelOverlap": True,
            "itemStyle": {
                "borderRadius": 6,
                "borderColor": "#fff",
                "borderWidth": 2
            },
            "label": {
                "show": True,
                "formatter": "{b}\n{d}%",
                "fontSize": 9,
                "overflow": "break"
            },
            "emphasis": {
                "itemStyle": {
                    "shadowBlur": 10,
                    "shadowOffsetX": 0,
                    "shadowColor": "rgba(0, 0, 0, 0.5)"
                },
                "label": {
                    "show": True,
                    "fontSize": 11,
                    "fontWeight": "bold"
                }
            },
            "labelLine": {
                "show": True,
                "length": 10,
                "length2": 5
            },
            "data": data,
            "animationType": "scale",
            "animationEasing": "elasticOut"
        }],
        "animationDuration": 1500,
        "animationEasing": "cubicInOut"
    }

def create_timeliness_chart(data, title, color):
    """Создает диаграмму для своевременности"""
    periods = [item['period'] for item in data]
    timely_data = [item['Своевременно'] for item in data]
    
    return {
        "tooltip": {
            "trigger": "axis",
            "formatter": "{b}: {c} шт",
            "backgroundColor": "rgba(255,255,255,0.9)",
            "borderColor": "#ddd",
            "textStyle": {"color": "#333"}
        },
        "xAxis": {
            "type": "category",
            "boundaryGap": False,
            "data": periods,
            "axisLine": {"show": True},
            "axisTick": {"show": True},
            "axisLabel": {"fontSize": 10}
        },
        "yAxis": {
            "type": "value",
            "min": 0,
            "axisLine": {"show": True},
            "axisTick": {"show": True},
            "splitLine": {"show": True, "lineStyle": {"color": "#f0f0f0"}},
            "axisLabel": {"formatter": "{value}", "fontSize": 10}
        },
        "series": [
            {
                "name": "Своевременно",
                "data": timely_data,
                "type": "line",
                "areaStyle": {
                    "color": {
                        "type": "linear",
                        "x": 0,
                        "y": 0,
                        "x2": 0,
                        "y2": 1,
                        "colorStops": [
                            {"offset": 0, "color": f"rgba({color}, 0.6)"},
                            {"offset": 1, "color": f"rgba({color}, 0.1)"}
                        ]
                    }
                },
                "lineStyle": {"color": f"rgb({color})", "width": 3},
                "itemStyle": {"color": f"rgb({color})"},
                "smooth": True,
                "symbol": "circle",
                "symbolSize": 6
            }
        ],
        "grid": {
            "left": "5%",
            "right": "5%",
            "bottom": "15%",
            "top": "15%",
            "containLabel": True
        },
        "animationDuration": 1000,
        "animationEasing": "cubicInOut"
    }

def create_delayed_chart(data, title, color):
    """Создает диаграмму для просроченных"""
    periods = [item['period'] for item in data]
    delayed_data = [item['Просрочено'] for item in data]
    
    return {
        "tooltip": {
            "trigger": "axis",
            "formatter": "{b}: {c} шт",
            "backgroundColor": "rgba(255,255,255,0.9)",
            "borderColor": "#ddd",
            "textStyle": {"color": "#333"}
        },
        "xAxis": {
            "type": "category",
            "boundaryGap": False,
            "data": periods,
            "axisLine": {"show": True},
            "axisTick": {"show": True},
            "axisLabel": {"fontSize": 10}
        },
        "yAxis": {
            "type": "value",
            "min": 0,
            "axisLine": {"show": True},
            "axisTick": {"show": True},
            "splitLine": {"show": True, "lineStyle": {"color": "#f0f0f0"}},
            "axisLabel": {"formatter": "{value}", "fontSize": 10}
        },
        "series": [
            {
                "name": "Просрочено",
                "data": delayed_data,
                "type": "line",
                "areaStyle": {
                    "color": {
                        "type": "linear",
                        "x": 0,
                        "y": 0,
                        "x2": 0,
                        "y2": 1,
                        "colorStops": [
                            {"offset": 0, "color": f"rgba({color}, 0.6)"},
                            {"offset": 1, "color": f"rgba({color}, 0.1)"}
                        ]
                    }
                },
                "lineStyle": {"color": f"rgb({color})", "width": 3},
                "itemStyle": {"color": f"rgb({color})"},
                "smooth": True,
                "symbol": "circle",
                "symbolSize": 6
            }
        ],
        "grid": {
            "left": "5%",
            "right": "5%",
            "bottom": "15%",
            "top": "15%",
            "containLabel": True
        },
        "animationDuration": 1000,
        "animationEasing": "cubicInOut"
    }

def create_order_accuracy_chart():
    return {
        "xAxis": {
            "type": "category",
            "boundaryGap": False,
            "data": months,
            "axisLine": {"show": True},
            "axisTick": {"show": True},
            "axisLabel": {"fontSize": 10}
        },
        "yAxis": {
            "type": "value",
            "min": 80,
            "max": 100,
            "axisLine": {"show": True},
            "axisTick": {"show": True},
            "splitLine": {"show": True, "lineStyle": {"color": "#f0f0f0"}},
            "axisLabel": {"formatter": "{value}%", "fontSize": 10}
        },
        "series": [
            {
                "data": order_accuracy,
                "type": "line",
                "areaStyle": {
                    "color": {
                        "type": "linear",
                        "x": 0,
                        "y": 0,
                        "x2": 0,
                        "y2": 1,
                        "colorStops": [
                            {"offset": 0, "color": "rgba(25, 118, 210, 0.6)"},
                            {"offset": 1, "color": "rgba(25, 118, 210, 0.1)"}
                        ]
                    }
                },
                "lineStyle": {"color": "#1976d2", "width": 3},
                "itemStyle": {"color": "#1976d2"},
                "smooth": True,
                "symbol": "circle",
                "symbolSize": 6
            }
        ],
        "grid": {
            "left": "5%",
            "right": "5%",
            "bottom": "15%",
            "top": "15%",
            "containLabel": True
        },
        "tooltip": {
            "trigger": "axis",
            "formatter": "{b}: {c}%",
            "backgroundColor": "rgba(255,255,255,0.9)",
            "borderColor": "#ddd",
            "textStyle": {"color": "#333"}
        },
        "animationDuration": 1000,
        "animationEasing": "cubicInOut"
    }

def create_inventory_accuracy_chart():
    return {
        "xAxis": {
            "type": "category",
            "boundaryGap": False,
            "data": months,
            "axisLine": {"show": True},
            "axisTick": {"show": True},
            "axisLabel": {"fontSize": 10}
        },
        "yAxis": {
            "type": "value",
            "min": 94,
            "max": 100,
            "axisLine": {"show": True},
            "axisTick": {"show": True},
            "splitLine": {"show": True, "lineStyle": {"color": "#f0f0f0"}},
            "axisLabel": {"formatter": "{value}%", "fontSize": 10}
        },
        "series": [
            {
                "data": inventory_accuracy,
                "type": "line",
                "areaStyle": {
                    "color": {
                        "type": "linear",
                        "x": 0,
                        "y": 0,
                        "x2": 0,
                        "y2": 1,
                        "colorStops": [
                            {"offset": 0, "color": "rgba(46, 125, 50, 0.6)"},
                            {"offset": 1, "color": "rgba(46, 125, 50, 0.1)"}
                        ]
                    }
                },
                "lineStyle": {"color": "#2e7d32", "width": 3},
                "itemStyle": {"color": "#2e7d32"},
                "smooth": True,
                "symbol": "circle",
                "symbolSize": 6
            }
        ],
        "grid": {
            "left": "5%",
            "right": "5%",
            "bottom": "15%",
            "top": "15%",
            "containLabel": True
        },
        "tooltip": {
            "trigger": "axis",
            "formatter": "{b}: {c}%",
            "backgroundColor": "rgba(255,255,255,0.9)",
            "borderColor": "#ddd",
            "textStyle": {"color": "#333"}
        },
        "animationDuration": 1000,
        "animationEasing": "cubicInOut"
    }

def create_orders_status_chart():
    return {
        "title": {
            "text": "Статус заказов",
            "left": "center",
            "textStyle": {
                "fontSize": 16,
                "fontWeight": "bold",
                "color": "#333"
            }
        },
        "tooltip": {
            "trigger": "item",
            "formatter": "{b}: {c} ({d}%)",
            "backgroundColor": "rgba(255,255,255,0.9)",
            "borderColor": "#ddd",
            "textStyle": {"color": "#333"}
        },
        "legend": {
            "orient": "vertical",
            "left": "left",
            "top": "center",
            "textStyle": {
                "fontSize": 12
            }
        },
        "series": [
            {
                "name": "Статус заказов",
                "type": "pie",
                "radius": ["40%", "70%"],
                "center": ["60%", "50%"],
                "avoidLabelOverlap": True,
                "itemStyle": {
                    "borderRadius": 6,
                    "borderColor": "#fff",
                    "borderWidth": 2
                },
                "label": {
                    "show": True,
                    "formatter": "{b}: {d}%",
                    "fontSize": 11
                },
                "emphasis": {
                    "itemStyle": {
                        "shadowBlur": 10,
                        "shadowOffsetX": 0,
                        "shadowColor": "rgba(0, 0, 0, 0.5)"
                    },
                    "label": {
                        "show": True,
                        "fontSize": 13,
                        "fontWeight": "bold"
                    }
                },
                "labelLine": {
                    "show": True
                },
                "data": [
                    {
                        "value": 64, 
                        "name": "Выполнено",
                        "itemStyle": {
                            "color": {
                                "type": "linear",
                                "x": 0,
                                "y": 0,
                                "x2": 1,
                                "y2": 0,
                                "colorStops": [
                                    {"offset": 0, "color": "#1B5E20"},
                                    {"offset": 1, "color": "#4CAF50"}
                                ]
                            }
                        }
                    },
                    {
                        "value": 28, 
                        "name": "В процессе",
                        "itemStyle": {
                            "color": {
                                "type": "linear",
                                "x": 0,
                                "y": 0,
                                "x2": 1,
                                "y2": 0,
                                "colorStops": [
                                    {"offset": 0, "color": "#0D2B4F"},
                                    {"offset": 1, "color": "#1976D2"}
                                ]
                            }
                        }
                    },
                    {
                        "value": 8, 
                        "name": "Просрочено",
                        "itemStyle": {
                            "color": {
                                "type": "linear",
                                "x": 0,
                                "y": 0,
                                "x2": 1,
                                "y2": 0,
                                "colorStops": [
                                    {"offset": 0, "color": "#B71C1C"},
                                    {"offset": 1, "color": "#F44336"}
                                ]
                            }
                        }
                    }
                ],
                "animationType": "scale",
                "animationEasing": "elasticOut"
            }
        ],
        "animationDuration": 1500,
        "animationEasing": "cubicInOut"
    }

def create_operations_type_chart(employee_name):
    ops_data = employee_operations_detail[employee_name]
    series_data = []
    colors = [
        '#0D2B4F', '#11345C', '#153D69', '#194676', '#1D4F83',
        '#215890', '#25619D', '#296AAA', '#2D73B7', '#317CC4',
        '#4A8BC9', '#6399CF', '#7CA8D5', '#95B7DB', '#AEC6E1'
    ]
    for i, (op_type, count) in enumerate(ops_data.items()):
        series_data.append({
            "name": op_type,
            "type": "bar",
            "stack": "total",
            "label": {"show": True, "position": "inside", "fontSize": 9},
            "emphasis": {"focus": "series"},
            "itemStyle": {"color": colors[i]},
            "data": [count]
        })
    return {
        "tooltip": {
            "trigger": "axis",
            "axisPointer": {"type": "shadow"},
            "formatter": "{b0}<br/>{a0}: {c0}"
        },
        "legend": {
            "data": list(ops_data.keys()),
            "top": "2%",
            "type": "scroll",
            "textStyle": {"fontSize": 10},
            "itemHeight": 8,
            "itemWidth": 8
        },
        "grid": {
            "left": "3%",
            "right": "4%",
            "bottom": "3%",
            "top": "15%",
            "containLabel": True
        },
        "xAxis": {
            "type": "category",
            "data": [employee_name],
            "axisLabel": {"fontSize": 11, 'fontWeight': 'bold'}
        },
        "yAxis": {
            "type": "value",
            "name": "Количество операций",
            "nameLocation": "middle",
            "nameGap": 25
        },
        "series": series_data,
        "animationDuration": 600,
        "animationEasing": "cubicInOut"
    }

# Функции для вкладки "Сравнение смен"
def create_shift_comparison_chart(shift_data):
    """Создает график сравнения ключевых показателей смен"""
    shifts = shift_data['shifts']
    metrics_data = shift_data['metrics']
    
    # Выбираем наиболее важные метрики для сравнения
    categories = [
        'Средняя выработка на сотрудника (опер/час)',
        'Точность комплектации (%)',
        'Процент брака (%)',
        'Среднее время отбора заказа (мин)',
        'Коэффициент использования оборудования (%)',
        'Показатель безопасности (дней без происшествий)'
    ]
    
    shift_a_data = []
    shift_b_data = []
    shift_c_data = []
    
    # Собираем данные для каждой категории
    for metric in categories:
        shift_a_data.append(metrics_data['Смена A (8:00-16:00)'][metric])
        shift_b_data.append(metrics_data['Смена B (16:00-24:00)'][metric])
        shift_c_data.append(metrics_data['Смена C (00:00-8:00)'][metric])
    
    return {
        "title": {
            "text": "Сравнение ключевых показателей эффективности смен",
            "left": "center",
            "textStyle": {
                "fontSize": 16,
                "fontWeight": "bold",
                "color": "#333"
            }
        },
        "tooltip": {
            "trigger": "axis",
            "axisPointer": {
                "type": "shadow"
            },
            "formatter": """function(params) {
                let result = params[0].name + '<br/>';
                params.forEach(function(item) {
                    result += item.seriesName + ': ' + item.value;
                    if (item.seriesName.includes('выработка')) {
                        result += ' опер/час';
                    } else if (item.seriesName.includes('%')) {
                        result += ' %';
                    } else if (item.seriesName.includes('время')) {
                        result += ' мин';
                    } else if (item.seriesName.includes('безопасности')) {
                        result += ' дней';
                    }
                    result += '<br/>';
                });
                return result;
            }"""
        },
        "legend": {
            "data": ['Смена A (8:00-16:00)', 'Смена B (16:00-24:00)', 'Смена C (00:00-8:00)'],
            "top": "5%",
            "textStyle": {
                "fontSize": 11
            }
        },
        "grid": {
            "left": "3%",
            "right": "4%",
            "bottom": "10%",
            "top": "15%",
            "containLabel": True
        },
        "xAxis": {
            "type": "category",
            "data": categories,
            "axisLabel": {
                "rotate": 45,
                "fontSize": 9,
                "interval": 0
            }
        },
        "yAxis": {
            "type": "value",
            "name": "Значение показателя",
            "axisLabel": {
                "fontSize": 10
            }
        },
        "series": [
            {
                "name": "Смена A (8:00-16:00)",
                "type": "bar",
                "data": shift_a_data,
                "itemStyle": {
                    "color": "#4CAF50"
                },
                "label": {
                    "show": True,
                    "position": "top",
                    "fontSize": 9
                },
                "barWidth": 20
            },
            {
                "name": "Смена B (16:00-24:00)",
                "type": "bar",
                "data": shift_b_data,
                "itemStyle": {
                    "color": "#2196F3"
                },
                "label": {
                    "show": True,
                    "position": "top",
                    "fontSize": 9
                },
                "barWidth": 20
            },
            {
                "name": "Смена C (00:00-8:00)",
                "type": "bar",
                "data": shift_c_data,
                "itemStyle": {
                    "color": "#FF9800"
                },
                "label": {
                    "show": True,
                    "position": "top",
                    "fontSize": 9
                },
                "barWidth": 20
            }
        ]
    }

def create_shift_hourly_chart(shift_data):
    """Создает график производительности по часам для каждой смены"""
    hourly_data = shift_data['hourly_data']
    
    hours = ['1-й час', '2-й час', '3-й час', '4-й час', '5-й час', '6-й час', '7-й час', '8-й час']
    
    shift_a_productivity = [data['productivity'] for data in hourly_data['Смена A (8:00-16:00)']]
    shift_b_productivity = [data['productivity'] for data in hourly_data['Смена B (16:00-24:00)']]
    shift_c_productivity = [data['productivity'] for data in hourly_data['Смена C (00:00-8:00)']]
    
    return {
        "title": {
            "text": "Динамика производительности в течение смены",
            "left": "center",
            "textStyle": {
                "fontSize": 16,
                "fontWeight": "bold",
                "color": "#333"
            }
        },
        "tooltip": {
            "trigger": "axis",
            "axisPointer": {
                "type": "cross"
            },
            "formatter": """function(params) {
                let result = params[0].name + '<br/>';
                params.forEach(function(item) {
                    result += item.seriesName + ': ' + item.value + ' у.е.<br/>';
                });
                return result;
            }"""
        },
        "legend": {
            "data": ['Смена A (8:00-16:00)', 'Смена B (16:00-24:00)', 'Смена C (00:00-8:00)'],
            "top": "5%",
            "textStyle": {
                "fontSize": 11
            }
        },
        "grid": {
            "left": "3%",
            "right": "4%",
            "bottom": "3%",
            "top": "15%",
            "containLabel": True
        },
        "xAxis": {
            "type": "category",
            "boundaryGap": False,
            "data": hours,
            "axisLabel": {
                "fontSize": 10
            }
        },
        "yAxis": {
            "type": "value",
            "name": "Производительность (у.е.)",
            "min": 50,
            "max": 140,
            "axisLabel": {
                "fontSize": 10,
                "formatter": "{value}"
            }
        },
        "series": [
            {
                "name": "Смена A (8:00-16:00)",
                "type": "line",
                "smooth": True,
                "data": shift_a_productivity,
                "itemStyle": {
                    "color": "#4CAF50"
                },
                "lineStyle": {
                    "width": 3
                },
                "symbol": "circle",
                "symbolSize": 8
            },
            {
                "name": "Смена B (16:00-24:00)",
                "type": "line",
                "smooth": True,
                "data": shift_b_productivity,
                "itemStyle": {
                    "color": "#2196F3"
                },
                "lineStyle": {
                    "width": 3
                },
                "symbol": "circle",
                "symbolSize": 8
            },
            {
                "name": "Смена C (00:00-8:00)",
                "type": "line",
                "smooth": True,
                "data": shift_c_productivity,
                "itemStyle": {
                    "color": "#FF9800"
                },
                "lineStyle": {
                    "width": 3
                },
                "symbol": "circle",
                "symbolSize": 8
            }
        ]
    }

def create_shift_quality_chart(shift_data):
    """Создает график сравнения показателей качества по сменам"""
    metrics_data = shift_data['metrics']
    
    quality_categories = [
        'Точность комплектации (%)',
        'Процент брака (%)',
        'Удовлетворенность клиентов (%)'
    ]
    
    shift_a_quality = [metrics_data['Смена A (8:00-16:00)'][cat] for cat in quality_categories]
    shift_b_quality = [metrics_data['Смена B (16:00-24:00)'][cat] for cat in quality_categories]
    shift_c_quality = [metrics_data['Смена C (00:00-8:00)'][cat] for cat in quality_categories]
    
    # Для процента брака инвертируем значения (чем меньше - тем лучше)
    shift_a_quality[1] = 100 - shift_a_quality[1] * 10  # Преобразуем в проценты
    shift_b_quality[1] = 100 - shift_b_quality[1] * 10
    shift_c_quality[1] = 100 - shift_c_quality[1] * 10
    
    return {
        "title": {
            "text": "Сравнение показателей качества работы смен",
            "left": "center",
            "textStyle": {
                "fontSize": 16,
                "fontWeight": "bold",
                "color": "#333"
            }
        },
        "tooltip": {
            "trigger": "axis",
            "axisPointer": {
                "type": "shadow"
            },
            "formatter": """function(params) {
                let result = params[0].name + '<br/>';
                params.forEach(function(item) {
                    let value = item.value;
                    if (item.seriesIndex === 0) {
                        value = metrics_data['Смена A (8:00-16:00)'][item.name.replace(' (инверс.)', '')];
                    } else if (item.seriesIndex === 1) {
                        value = metrics_data['Смена B (16:00-24:00)'][item.name.replace(' (инверс.)', '')];
                    } else if (item.seriesIndex === 2) {
                        value = metrics_data['Смена C (00:00-8:00)'][item.name.replace(' (инверс.)', '')];
                    }
                    
                    result += item.seriesName + ': ' + value.toFixed(1);
                    if (item.name.includes('брак')) {
                        result += ' %';
                    } else {
                        result += ' %';
                    }
                    result += '<br/>';
                });
                return result;
            }"""
        },
        "legend": {
            "data": ['Смена A (8:00-16:00)', 'Смена B (16:00-24:00)', 'Смена C (00:00-8:00)'],
            "top": "5%",
            "textStyle": {
                "fontSize": 11
            }
        },
        "radar": {
            "indicator": [
                { "name": "Точность комплектации", "max": 100 },
                { "name": "Отсутствие брака (инверс.)", "max": 100 },
                { "name": "Удовлетворенность клиентов", "max": 100 }
            ],
            "radius": "65%",
            "center": ["50%", "55%"]
        },
        "series": [
            {
                "name": "Показатели качества",
                "type": "radar",
                "data": [
                    {
                        "value": shift_a_quality,
                        "name": "Смена A (8:00-16:00)",
                        "itemStyle": {
                            "color": "#4CAF50"
                        },
                        "areaStyle": {
                            "color": "rgba(76, 175, 80, 0.3)"
                        }
                    },
                    {
                        "value": shift_b_quality,
                        "name": "Смена B (16:00-24:00)",
                        "itemStyle": {
                            "color": "#2196F3"
                        },
                        "areaStyle": {
                            "color": "rgba(33, 150, 243, 0.3)"
                        }
                    },
                    {
                        "value": shift_c_quality,
                        "name": "Смена C (00:00-8:00)",
                        "itemStyle": {
                            "color": "#FF9800"
                        },
                        "areaStyle": {
                            "color": "rgba(255, 152, 0, 0.3)"
                        }
                    }
                ]
            }
        ]
    }

def create_shift_efficiency_chart(shift_data):
    """Создает график сравнения эффективности использования ресурсов"""
    metrics_data = shift_data['metrics']
    
    efficiency_categories = [
        'Коэффициент использования оборудования (%)',
        'Эффективность использования площади (%)',
        'Средняя загрузка сотрудника (%)'
    ]
    
    shift_a_efficiency = [metrics_data['Смена A (8:00-16:00)'][cat] for cat in efficiency_categories]
    shift_b_efficiency = [metrics_data['Смена B (16:00-24:00)'][cat] for cat in efficiency_categories]
    shift_c_efficiency = [metrics_data['Смена C (00:00-8:00)'][cat] for cat in efficiency_categories]
    
    return {
        "title": {
            "text": "Эффективность использования ресурсов по сменам",
            "left": "center",
            "textStyle": {
                "fontSize": 16,
                "fontWeight": "bold",
                "color": "#333"
            }
        },
        "tooltip": {
            "trigger": "axis",
            "axisPointer": {
                "type": "shadow"
            },
            "formatter": "{b}: {c}%"
        },
        "legend": {
            "data": ['Смена A (8:00-16:00)', 'Смена B (16:00-24:00)', 'Смена C (00:00-8:00)'],
            "top": "5%",
            "textStyle": {
                "fontSize": 11
            }
        },
        "grid": {
            "left": "3%",
            "right": "4%",
            "bottom": "10%",
            "top": "15%",
            "containLabel": True
        },
        "xAxis": {
            "type": "category",
            "data": ['Использование оборудования', 'Использование площади', 'Загрузка сотрудников'],
            "axisLabel": {
                "fontSize": 10
            }
        },
        "yAxis": {
            "type": "value",
            "name": "Процент использования (%)",
            "min": 60,
            "max": 100,
            "axisLabel": {
                "fontSize": 10,
                "formatter": "{value}%"
            }
        },
        "series": [
            {
                "name": "Смена A (8:00-16:00)",
                "type": "bar",
                "data": shift_a_efficiency,
                "itemStyle": {
                    "color": "#4CAF50"
                },
                "label": {
                    "show": True,
                    "position": "top",
                    "formatter": "{c}%",
                    "fontSize": 9
                },
                "barWidth": 25
            },
            {
                "name": "Смена B (16:00-24:00)",
                "type": "bar",
                "data": shift_b_efficiency,
                "itemStyle": {
                    "color": "#2196F3"
                },
                "label": {
                    "show": True,
                    "position": "top",
                    "formatter": "{c}%",
                    "fontSize": 9
                },
                "barWidth": 25
            },
            {
                "name": "Смена C (00:00-8:00)",
                "type": "bar",
                "data": shift_c_efficiency,
                "itemStyle": {
                    "color": "#FF9800"
                },
                "label": {
                    "show": True,
                    "position": "top",
                    "formatter": "{c}%",
                    "fontSize": 9
                },
                "barWidth": 25
            }
        ]
    }

# Инициализация приложения
app = dash.Dash(__name__, suppress_callback_exceptions=True)

# Загрузка фонового изображения
try:
    with open("Рисунок1.png", "rb") as image_file:
        encoded_image = base64.b64encode(image_file.read()).decode()
except FileNotFoundError:
    encoded_image = ""

# Основной layout
app.layout = html.Div([
    # Только одно модальное окно для аналитики (убрано модальное окно операций)
    html.Div([
        html.Div([
            html.Div([
                html.H3("Аналитика производительности", 
                       style={'margin': '0', 'color': '#333', 'flex': '1', 'fontSize': '28px'}),
                html.Button(
                    "✕", 
                    id="close-analytics-modal",
                    style={
                        'background': '#f0f0f0',
                        'border': 'none',
                        'fontSize': '32px',
                        'cursor': 'pointer',
                        'color': '#666',
                        'width': '50px',
                        'height': '50px',
                        'borderRadius': '50%',
                        'display': 'flex',
                        'alignItems': 'center',
                        'justifyContent': 'center',
                        'transition': 'all 0.2s ease'
                    }
                )
            ], style={
                'display': 'flex',
                'justifyContent': 'space-between',
                'alignItems': 'center',
                'padding': '30px',
                'borderBottom': '2px solid #eee',
                'background': 'linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%)'
            }),
            html.Div([
                html.Div(id="analytics-employee-name", 
                        style={'fontSize': '24px', 'fontWeight': 'bold', 'marginBottom': '20px', 'color': '#1976d2', 'textAlign': 'center'}),
                html.Div([
                    html.Div([
                        html.Div("Всего операций", style={'color': '#666', 'fontSize': '14px', 'marginBottom': '8px', 'textAlign': 'center'}),
                        html.Div(id="total-operations-kpi", style={'color': '#1976d2', 'fontSize': '28px', 'fontWeight': 'bold', 'textAlign': 'center'})
                    ], className='analytics-kpi-card'),
                    html.Div([
                        html.Div("Собрано заказов", style={'color': '#666', 'fontSize': '14px', 'marginBottom': '8px', 'textAlign': 'center'}),
                        html.Div(id="orders-completed-kpi", style={'color': '#2e7d32', 'fontSize': '28px', 'fontWeight': 'bold', 'textAlign': 'center'})
                    ], className='analytics-kpi-card'),
                    html.Div([
                        html.Div("Время работы", style={'color': '#666', 'fontSize': '14px', 'marginBottom': '8px', 'textAlign': 'center'}),
                        html.Div(id="work-time-kpi", style={'color': '#ed6c02', 'fontSize': '28px', 'fontWeight': 'bold', 'textAlign': 'center'})
                    ], className='analytics-kpi-card'),
                    html.Div([
                        html.Div("Время простоя", style={'color': '#666', 'fontSize': '14px', 'marginBottom': '8px', 'textAlign': 'center'}),
                        html.Div(id="idle-time-kpi", style={'color': '#d32f2f', 'fontSize': '28px', 'fontWeight': 'bold', 'textAlign': 'center'})
                    ], className='analytics-kpi-card')
                ], className="analytics-kpi-row"),
                html.Div([
                    html.Div([
                        html.Div([
                            html.H4("Распределение операций по типам", 
                                   style={'color': '#333', 'marginBottom': '15px', 'fontSize': '18px', 'fontWeight': 'bold'}),
                            dash_echarts.DashECharts(
                                id="operations-type-chart",
                                option={},
                                style={'height': '350px', 'width': '100%'}
                            )
                        ], className='analytics-chart-card', style={'height': '400px'}),
                        html.Div([
                            html.H4("Распределение времени", 
                                   style={'color': '#333', 'marginBottom': '15px', 'fontSize': '18px', 'fontWeight': 'bold'}),
                            dash_echarts.DashECharts(
                                id="time-distribution-chart",
                                option={},
                                style={'height': '300px', 'width': '100%'}
                            )
                        ], className='analytics-chart-card', style={'height': '350px'})
                    ], className="analytics-left-column"),
                    html.Div([
                        html.Div([
                            html.H4("Временные интервалы операций", 
                                   style={'color': '#333', 'marginBottom': '15px', 'fontSize': '18px', 'fontWeight': 'bold'}),
                            dash_echarts.DashECharts(
                                id="time-intervals-chart",
                                option={},
                                style={'height': '300px', 'width': '100%'}
                            )
                        ], className='analytics-chart-card', style={'height': '350px'}),
                        html.Div([
                            html.H4("Детальная статистика по операциям", 
                                   style={'color': '#333', 'marginBottom': '15px', 'fontSize': '18px', 'fontWeight': 'bold'}),
                            html.Div(id="operations-stats-table", className="operations-stats-table")
                        ], className='analytics-chart-card', style={'height': '250px', 'overflowY': 'auto'}),
                        html.Div([
                            html.H4("Типы собранных заказов", 
                                   style={'color': '#333', 'marginBottom': '15px', 'fontSize': '18px', 'fontWeight': 'bold'}),
                            dash_echarts.DashECharts(
                                id="order-types-chart",
                                option={},
                                style={'height': '250px', 'width': '100%'}
                            )
                        ], className='analytics-chart-card', style={'height': '300px'})
                    ], className="analytics-right-column")
                ], className="analytics-content-row")
            ], style={'padding': '25px', 'height': 'calc(100% - 100px)', 'overflowY': 'auto'})
        ], id="analytics-modal-content", className="modal-content")
    ], id="analytics-modal", className="modal-hidden"),
    
    # Модальное окно для штрафов
    html.Div([
        html.Div([
            html.Div([
                html.H3("Детализация штрафов", 
                       style={'margin': '0', 'color': '#333', 'flex': '1', 'fontSize': '28px'}),
                html.Button(
                    "✕", 
                    id="close-fines-modal",
                    style={
                        'background': '#f0f0f0',
                        'border': 'none',
                        'fontSize': '32px',
                        'cursor': 'pointer',
                        'color': '#666',
                        'width': '50px',
                        'height': '50px',
                        'borderRadius': '50%',
                        'display': 'flex',
                        'alignItems': 'center',
                        'justifyContent': 'center',
                        'transition': 'all 0.2s ease'
                    }
                )
            ], style={
                'display': 'flex',
                'justifyContent': 'space-between',
                'alignItems': 'center',
                'padding': '30px',
                'borderBottom': '2px solid #eee',
                'background': 'linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%)'
            }),
            html.Div([
                html.Div(id="fines-employee-name", 
                        style={'fontSize': '24px', 'fontWeight': 'bold', 'marginBottom': '20px', 'color': '#B71C1C', 'textAlign': 'center'}),
                html.Div([
                    html.Div([
                        html.Div("Количество штрафов", style={'color': '#666', 'fontSize': '14px', 'marginBottom': '8px', 'textAlign': 'center'}),
                        html.Div(id="fines-count-kpi", style={'color': '#B71C1C', 'fontSize': '28px', 'fontWeight': 'bold', 'textAlign': 'center'})
                    ], className='analytics-kpi-card'),
                    html.Div([
                        html.Div("Общая сумма", style={'color': '#666', 'fontSize': '14px', 'marginBottom': '8px', 'textAlign': 'center'}),
                        html.Div(id="fines-total-kpi", style={'color': '#D32F2F', 'fontSize': '28px', 'fontWeight': 'bold', 'textAlign': 'center'})
                    ], className='analytics-kpi-card'),
                    html.Div([
                        html.Div("Средний штраф", style={'color': '#666', 'fontSize': '14px', 'marginBottom': '8px', 'textAlign': 'center'}),
                        html.Div(id="fines-avg-kpi", style={'color': '#F44336', 'fontSize': '28px', 'fontWeight': 'bold', 'textAlign': 'center'})
                    ], className='analytics-kpi-card'),
                    html.Div([
                        html.Div("Дата последнего", style={'color': '#666', 'fontSize': '14px', 'marginBottom': '8px', 'textAlign': 'center'}),
                        html.Div(id="fines-last-date", style={'color': '#666', 'fontSize': '24px', 'fontWeight': 'bold', 'textAlign': 'center'})
                    ], className='analytics-kpi-card')
                ], className="analytics-kpi-row", style={'marginBottom': '25px'}),
                dash_echarts.DashECharts(
                    id="fines-employee-chart",
                    option={},
                    style={'height': '500px', 'width': '100%'}
                )
            ], style={'padding': '25px', 'height': 'calc(100% - 100px)', 'overflowY': 'auto'})
        ], id="fines-modal-content", className="modal-content")
    ], id="fines-modal", className="modal-hidden"),
    
    # Store для хранения состояния
    dcc.Store(id='selected-employee', data=''),
    dcc.Store(id='current-table-view', data='all'),
    dcc.Store(id='selected-analytics-employee', data=''),
    dcc.Store(id='timeliness-period', data='week'),
    dcc.Store(id='timeliness-data', data={}),
    dcc.Store(id='fines-data', data={}),
    dcc.Store(id='fines-period', data='week'),
    dcc.Store(id='selected-fines-employee', data=''),
    dcc.Store(id='shift-comparison-data', data=generate_shift_comparison_data()),
    
    # Основной контент с вкладками
    html.Div([
        # Шапка с названием дашборда
        html.Div([
            html.H1("Складской Дашборд", 
                   style={'color': 'black', 'margin': '0', 'fontSize': '32px', 'fontWeight': 'bold', 'backgroundColor': '#ffd910'}),
            html.Div(f"Обновлено: {datetime.now().strftime('%d.%m.%Y %H:%M')}", 
                    style={'color': '#333', 'fontSize': '16px'})
        ], className="header dashboard-element", style={'animationDelay': '0.1s'}),
        
        # Вкладки с использованием dcc.Tabs
        dcc.Tabs(id="main-tabs", value='general', children=[
            dcc.Tab(
                label='Общая сводка',
                value='general',
                className='custom-tab',
                selected_className='custom-tab--selected',
                children=[
                    html.Div([
                        # Первая строка - KPI карточки с анимацией
                        html.Div([
                            html.Div([
                                html.Div("Выполнено вовремя", style={'color': '#666', 'fontSize': '16px', 'marginBottom': '8px', 'textAlign': 'center'}),
                                html.Div("94%", style={'color': '#2e7d32', 'fontSize': '36px', 'fontWeight': 'bold', 'marginBottom': '8px', 'textAlign': 'center'}),
                                html.Div("↗ 5.2% с прошлой недели", style={'color': '#2e7d32', 'fontSize': '14px', 'textAlign': 'center'})
                            ], className='kpi-card dashboard-element', style={'animationDelay': '0.2s'}),
                            html.Div([
                                html.Div("Ср. время операции", style={'color': '#666', 'fontSize': '16px', 'marginBottom': '8px', 'textAlign': 'center'}),
                                html.Div("2.1 мин", style={'color': '#1976d2', 'fontSize': '36px', 'fontWeight': 'bold', 'marginBottom': '8px', 'textAlign': 'center'}),
                                html.Div("↘ 0.3 мин с прошлой недели", style={'color': '#1976d2', 'fontSize': '14px', 'textAlign': 'center'})
                            ], className='kpi-card dashboard-element', style={'animationDelay': '0.3s'}),
                            html.Div([
                                html.Div("Точность заказов", style={'color': '#666', 'fontSize': '16px', 'marginBottom': '8px', 'textAlign': 'center'}),
                                html.Div("98.7%", style={'color': '#ed6c02', 'fontSize': '36px', 'fontWeight': 'bold', 'marginBottom': '8px', 'textAlign': 'center'}),
                                html.Div("↗ 1.1% с прошлой недели", style={'color': '#ed6c02', 'fontSize': '14px', 'textAlign': 'center'})
                            ], className='kpi-card dashboard-element', style={'animationDelay': '0.4s'}),
                            html.Div([
                                html.Div("Общий заработок", style={'color': '#666', 'fontSize': '16px', 'marginBottom': '8px', 'textAlign': 'center'}),
                                html.Div("612,400 ₽", style={'color': '#9c27b0', 'fontSize': '36px', 'fontWeight': 'bold', 'marginBottom': '8px', 'textAlign': 'center'}),
                                html.Div("↗ 28,700 ₽ с прошлой смены", style={'color': '#9c27b0', 'fontSize': '14px', 'textAlign': 'center'})
                            ], className='kpi-card dashboard-element', style={'animationDelay': '0.5s'})
                        ], className="kpi-row"),
                        
                        # Вторая строка - Основные графики и таблица
                        html.Div([
                            html.Div([
                                html.Div([
                                    html.H3("Производительность сотрудников", 
                                           style={'color': '#333', 'margin': '0', 'fontSize': '20px', 'flex': '1', 'fontWeight': 'bold'}),
                                    html.Div([
                                        html.Button(
                                            "←",
                                            id="prev-table",
                                            className="nav-btn",
                                            style={'marginRight': '10px'}
                                        ),
                                        html.Div(id="table-title", 
                                                style={
                                                    'fontSize': '16px', 
                                                    'fontWeight': 'bold', 
                                                    'color': '#1976d2',
                                                    'minWidth': '120px',
                                                    'textAlign': 'center'
                                                }),
                                        html.Button(
                                            "→",
                                            id="next-table",
                                            className="nav-btn",
                                            style={'marginLeft': '10px'}
                                        )
                                    ], style={'display': 'flex', 'alignItems': 'center'})
                                ], style={
                                    'display': 'flex', 
                                    'justifyContent': 'space-between', 
                                    'alignItems': 'center',
                                    'background': 'white', 
                                    'padding': '20px', 
                                    'borderRadius': '12px 12px 0 0', 
                                    'margin': '0'
                                }),
                                html.Div([
                                    html.Div([
                                        html.Table([
                                            html.Thead(html.Tr([
                                                html.Th('Сотрудник', style={'color': '#666', 'padding': '12px', 'textAlign': 'left', 'fontSize': '14px', 'borderBottom': '2px solid #eee', 'background': '#f8f9fa'}),
                                                html.Th('Операции', style={'color': '#666', 'padding': '12px', 'textAlign': 'left', 'fontSize': '14px', 'borderBottom': '2px solid #eee', 'background': '#f8f9fa'}),
                                                html.Th('Время', style={'color': '#666', 'padding': '12px', 'textAlign': 'left', 'fontSize': '14px', 'borderBottom': '2px solid #eee', 'background': '#f8f9fa'}),
                                                html.Th('Заработок', style={'color': '#666', 'padding': '12px', 'textAlign': 'left', 'fontSize': '14px', 'borderBottom': '2px solid #eee', 'background': '#f8f9fa'}),
                                                html.Th('Время первой операции', style={'color': '#666', 'padding': '12px', 'textAlign': 'left', 'fontSize': '14px', 'borderBottom': '2px solid #eee', 'background': '#f8f9fa'})
                                            ])),
                                            html.Tbody([
                                                html.Tr([
                                                    html.Td(
                                                        html.A(
                                                            row['Сотрудник'], 
                                                            href='#',
                                                            id={'type': 'employee', 'index': idx},
                                                            style={
                                                                'color': '#1976d2', 
                                                                'textDecoration': 'none',
                                                                'cursor': 'pointer',
                                                                'fontWeight': 'bold',
                                                                'transition': 'all 0.3s ease',
                                                                'fontSize': '14px'
                                                            }
                                                        ), 
                                                        style={'padding': '12px', 'borderBottom': '1px solid #eee', 'fontSize': '14px', 'transition': 'all 0.3s ease'}
                                                    ),
                                                    html.Td(str(row['Общее_кол_операций']), style={'color': '#333', 'padding': '12px', 'borderBottom': '1px solid #eee', 'fontSize': '14px', 'fontWeight': 'bold', 'transition': 'all 0.3s ease'}),
                                                    html.Td(f"{row['Ср_время_на_операцию']} мин", style={'color': '#d32f2f' if row['Ср_время_на_операцию'] > 2.5 else '#2e7d32', 'padding': '12px', 'borderBottom': '1px solid #eee', 'fontSize': '14px', 'fontWeight': 'bold', 'transition': 'all 0.3s ease'}),
                                                    html.Td(f"{row['Заработок']:,} ₽", style={'color': '#333', 'padding': '12px', 'borderBottom': '1px solid #eee', 'fontSize': '14px', 'fontWeight': 'bold', 'transition': 'all 0.3s ease'}),
                                                    html.Td(row['Время_первой_операции'], style={'color': '#9c27b0', 'padding': '12px', 'borderBottom': '1px solid #eee', 'fontSize': '14px', 'fontWeight': 'bold', 'transition': 'all 0.3s ease'})
                                                ]) for idx, row in df_performance.iterrows()
                                            ])
                                        ], style={'width': '100%', 'borderCollapse': 'collapse'})
                                    ], id="table-all-employees", className="table-view active"),
                                    html.Div([
                                        html.Table([
                                            html.Thead(html.Tr([
                                                html.Th('Сотрудник', style={'color': '#666', 'padding': '12px', 'textAlign': 'left', 'fontSize': '14px', 'borderBottom': '2px solid #eee', 'background': '#f8f9fa'}),
                                                html.Th('Операции', style={'color': '#666', 'padding': '12px', 'textAlign': 'left', 'fontSize': '14px', 'borderBottom': '2px solid #eee', 'background': '#f8f9fa'}),
                                                html.Th('Время', style={'color': '#666', 'padding': '12px', 'textAlign': 'left', 'fontSize': '14px', 'borderBottom': '2px solid #eee', 'background': '#f8f9fa'}),
                                                html.Th('Заработок', style={'color': '#666', 'padding': '12px', 'textAlign': 'left', 'fontSize': '14px', 'borderBottom': '2px solid #eee', 'background': '#f8f9fa'}),
                                                html.Th('Время первой операции', style={'color': '#666', 'padding': '12px', 'textAlign': 'left', 'fontSize': '14px', 'borderBottom': '2px solid #eee', 'background': '#f8f9fa'})
                                            ])),
                                            html.Tbody([
                                                html.Tr([
                                                    html.Td(
                                                        html.A(
                                                            row['Сотрудник'], 
                                                            href='#',
                                                            id={'type': 'best-employee', 'index': pos},
                                                            style={
                                                                'color': '#2e7d32', 
                                                                'textDecoration': 'none',
                                                                'cursor': 'pointer',
                                                                'fontWeight': 'bold',
                                                                'transition': 'all 0.3s ease',
                                                                'fontSize': '14px'
                                                            }
                                                        ), 
                                                        style={'padding': '12px', 'borderBottom': '1px solid #eee', 'fontSize': '14px', 'transition': 'all 0.3s ease'}
                                                    ),
                                                    html.Td(str(row['Общее_кол_операций']), style={'color': '#2e7d32', 'padding': '12px', 'borderBottom': '1px solid #eee', 'fontSize': '14px', 'fontWeight': 'bold', 'transition': 'all 0.3s ease'}),
                                                    html.Td(f"{row['Ср_время_на_операцию']} мин", style={'color': '#2e7d32', 'padding': '12px', 'borderBottom': '1px solid #eee', 'fontSize': '14px', 'fontWeight': 'bold', 'transition': 'all 0.3s ease'}),
                                                    html.Td(f"{row['Заработок']:,} ₽", style={'color': '#2e7d32', 'padding': '12px', 'borderBottom': '1px solid #eee', 'fontSize': '14px', 'fontWeight': 'bold', 'transition': 'all 0.3s ease'}),
                                                    html.Td(row['Время_первой_операции'], style={'color': '#9c27b0', 'padding': '12px', 'borderBottom': '1px solid #eee', 'fontSize': '14px', 'fontWeight': 'bold', 'transition': 'all 0.3s ease'})
                                                ]) for pos, (idx, row) in enumerate(top_5_best.iterrows())
                                            ])
                                        ], style={'width': '100%', 'borderCollapse': 'collapse'})
                                    ], id="table-top-best", className="table-view"),
                                    html.Div([
                                        html.Table([
                                            html.Thead(html.Tr([
                                                html.Th('Сотрудник', style={'color': '#666', 'padding': '12px', 'textAlign': 'left', 'fontSize': '14px', 'borderBottom': '2px solid #eee', 'background': '#f8f9fa'}),
                                                html.Th('Операции', style={'color': '#666', 'padding': '12px', 'textAlign': 'left', 'fontSize': '14px', 'borderBottom': '2px solid #eee', 'background': '#f8f9fa'}),
                                                html.Th('Время', style={'color': '#666', 'padding': '12px', 'textAlign': 'left', 'fontSize': '14px', 'borderBottom': '2px solid #eee', 'background': '#f8f9fa'}),
                                                html.Th('Заработок', style={'color': '#666', 'padding': '12px', 'textAlign': 'left', 'fontSize': '14px', 'borderBottom': '2px solid #eee', 'background': '#f8f9fa'}),
                                                html.Th('Время первой операции', style={'color': '#666', 'padding': '12px', 'textAlign': 'left', 'fontSize': '14px', 'borderBottom': '2px solid #eee', 'background': '#f8f9fa'})
                                            ])),
                                            html.Tbody([
                                                html.Tr([
                                                    html.Td(
                                                        html.A(
                                                            row['Сотрудник'], 
                                                            href='#',
                                                            id={'type': 'worst-employee', 'index': pos},
                                                            style={
                                                                'color': '#d32f2f', 
                                                                'textDecoration': 'none',
                                                                'cursor': 'pointer',
                                                                'fontWeight': 'bold',
                                                                'transition': 'all 0.3s ease',
                                                                'fontSize': '14px'
                                                            }
                                                        ), 
                                                        style={'padding': '12px', 'borderBottom': '1px solid #eee', 'fontSize': '14px', 'transition': 'all 0.3s ease'}
                                                    ),
                                                    html.Td(str(row['Общее_кол_операций']), style={'color': '#d32f2f', 'padding': '12px', 'borderBottom': '1px solid #eee', 'fontSize': '14px', 'fontWeight': 'bold', 'transition': 'all 0.3s ease'}),
                                                    html.Td(f"{row['Ср_время_на_операцию']} мин", style={'color': '#d32f2f', 'padding': '12px', 'borderBottom': '1px solid #eee', 'fontSize': '14px', 'fontWeight': 'bold', 'transition': 'all 0.3s ease'}),
                                                    html.Td(f"{row['Заработок']:,} ₽", style={'color': '#d32f2f', 'padding': '12px', 'borderBottom': '1px solid #eee', 'fontSize': '14px', 'fontWeight': 'bold', 'transition': 'all 0.3s ease'}),
                                                    html.Td(row['Время_первой_операции'], style={'color': '#9c27b0', 'padding': '12px', 'borderBottom': '1px solid #eee', 'fontSize': '14px', 'fontWeight': 'bold', 'transition': 'all 0.3s ease'})
                                                ]) for pos, (idx, row) in enumerate(top_5_worst.iterrows())
                                            ])
                                        ], style={'width': '100%', 'borderCollapse': 'collapse'})
                                    ], id="table-top-worst", className="table-view")
                                ], className="table-container dashboard-element", id="table-container", style={'animationDelay': '0.6s', 'height': '520px'})
                            ], className="left-panel dashboard-element", style={'animationDelay': '0.6s'}),
                            
                            html.Div([
                                html.Div([
                                    html.Div([
                                        html.H3("Точность заказов", style={'color': '#333', 'marginBottom': '15px', 'fontSize': '18px', 'fontWeight': 'bold'}),
                                        dash_echarts.DashECharts(
                                            id='order-accuracy-chart',
                                            option=create_order_accuracy_chart(),
                                            style={'height': '250px', 'width': '100%'}
                                        )
                                    ], className='chart-card dashboard-element', style={'animationDelay': '0.7s'}),
                                    html.Div([
                                        html.H3("Точность инвентаря", style={'color': '#333', 'marginBottom': '15px', 'fontSize': '18px', 'fontWeight': 'bold'}),
                                        dash_echarts.DashECharts(
                                            id='inventory-accuracy-chart',
                                            option=create_inventory_accuracy_chart(),
                                            style={'height': '250px', 'width': '100%'}
                                        )
                                    ], className='chart-card dashboard-element', style={'animationDelay': '0.8s'})
                                ], className="charts-row"),
                                html.Div([
                                    dash_echarts.DashECharts(
                                        id='orders-status-chart',
                                        option=create_orders_status_chart(),
                                        style={'height': '300px', 'width': '100%'}
                                    )
                                ], className="chart-card status-orders-card dashboard-element", style={'animationDelay': '0.9s', 'height': '350px'})
                            ], className="right-panel dashboard-element", style={'animationDelay': '0.7s'})
                        ], className="main-content")
                    ], style={'padding': '10px'})
                ]
            ),
            dcc.Tab(
                label='Своевременность',
                value='timeliness',
                className='custom-tab',
                selected_className='custom-tab--selected',
                children=[
                    html.Div([
                        # Фильтр по дате
                        html.Div([
                            html.Div([
                                html.H4("Фильтр по дате", style={'color': '#333', 'margin': '0', 'fontSize': '18px', 'fontWeight': 'bold'}),
                                html.Div([
                                    dcc.DatePickerRange(
                                        id='date-range-picker',
                                        start_date=datetime.now() - timedelta(days=7),
                                        end_date=datetime.now(),
                                        display_format='DD.MM.YYYY',
                                        style={'marginRight': '20px', 'width': '100%'}
                                    ),
                                ], style={'display': 'flex', 'alignItems': 'center', 'marginTop': '10px'})
                            ], style={'background': 'white', 'padding': '20px', 'borderRadius': '12px', 'boxShadow': '0 4px 6px rgba(0,0,0,0.1)'})
                        ], style={'marginBottom': '25px'}),
                        
                        # Первая строка - KPI карточки для своевременности
                        html.Div([
                            html.Div([
                                html.Div("Приходов принято в срок", style={'color': '#666', 'fontSize': '16px', 'marginBottom': '8px', 'textAlign': 'center'}),
                                html.Div(id="timely-arrivals-kpi", style={'color': '#4CAF50', 'fontSize': '36px', 'fontWeight': 'bold', 'marginBottom': '8px', 'textAlign': 'center'}),
                                html.Div(id="timely-arrivals-trend", style={'color': '#4CAF50', 'fontSize': '14px', 'textAlign': 'center'})
                            ], className='kpi-card dashboard-element', style={'animationDelay': '0.2s'}),
                            html.Div([
                                html.Div("Собрано заказов в срок", style={'color': '#666', 'fontSize': '16px', 'marginBottom': '8px', 'textAlign': 'center'}),
                                html.Div(id="timely-orders-kpi", style={'color': '#2196F3', 'fontSize': '36px', 'fontWeight': 'bold', 'marginBottom': '8px', 'textAlign': 'center'}),
                                html.Div(id="timely-orders-trend", style={'color': '#2196F3', 'fontSize': '14px', 'textAlign': 'center'})
                            ], className='kpi-card dashboard-element', style={'animationDelay': '0.3s'}),
                            html.Div([
                                html.Div("Просроченных приходов", style={'color': '#666', 'fontSize': '16px', 'marginBottom': '8px', 'textAlign': 'center'}),
                                html.Div(id="delayed-arrivals-kpi", style={'color': '#F44336', 'fontSize': '36px', 'fontWeight': 'bold', 'marginBottom': '8px', 'textAlign': 'center'}),
                                html.Div(id="delayed-arrivals-trend", style={'color': '#F44336', 'fontSize': '14px', 'textAlign': 'center'})
                            ], className='kpi-card dashboard-element', style={'animationDelay': '0.4s'}),
                            html.Div([
                                html.Div("Просроченных заказов", style={'color': '#666', 'fontSize': '16px', 'marginBottom': '8px', 'textAlign': 'center'}),
                                html.Div(id="delayed-orders-kpi", style={'color': '#FF9800', 'fontSize': '36px', 'fontWeight': 'bold', 'marginBottom': '8px', 'textAlign': 'center'}),
                                html.Div(id="delayed-orders-trend", style={'color': '#FF9800', 'fontSize': '14px', 'textAlign': 'center'})
                            ], className='kpi-card dashboard-element', style={'animationDelay': '0.5s'})
                        ], className="kpi-row"),
                        
                        # Диаграммы заказов
                        html.Div([
                            # Ювелс
                            html.Div([
                                html.Div([
                                    html.H3("Собрано вовремя: Ювелс", 
                                           style={'color': '#333', 'marginBottom': '15px', 'fontSize': '18px', 'fontWeight': 'bold'}),
                                    dash_echarts.DashECharts(
                                        id='timely-yuvels-chart',
                                        option={},
                                        style={'height': '300px', 'width': '100%'}
                                    )
                                ], className='chart-card dashboard-element', style={'animationDelay': '0.6s'}),
                                html.Div([
                                    html.H3("Просрочено: Ювелс", 
                                           style={'color': '#333', 'marginBottom': '15px', 'fontSize': '18px', 'fontWeight': 'bold'}),
                                    dash_echarts.DashECharts(
                                        id='delayed-yuvels-chart',
                                        option={},
                                        style={'height': '300px', 'width': '100%'}
                                    )
                                ], className='chart-card dashboard-element', style={'animationDelay': '0.7s'})
                            ], className="charts-row"),
                            
                            # Клиент
                            html.Div([
                                html.Div([
                                    html.H3("Собрано вовремя: Клиент", 
                                           style={'color': '#333', 'marginBottom': '15px', 'fontSize': '18px', 'fontWeight': 'bold'}),
                                    dash_echarts.DashECharts(
                                        id='timely-client-chart',
                                        option={},
                                        style={'height': '300px', 'width': '100%'}
                                    )
                                ], className='chart-card dashboard-element', style={'animationDelay': '0.8s'}),
                                html.Div([
                                    html.H3("Просрочено: Клиент", 
                                           style={'color': '#333', 'marginBottom': '15px', 'fontSize': '18px', 'fontWeight': 'bold'}),
                                    dash_echarts.DashECharts(
                                        id='delayed-client-chart',
                                        option={},
                                        style={'height': '300px', 'width': '100%'}
                                    )
                                ], className='chart-card dashboard-element', style={'animationDelay': '0.9s'})
                            ], className="charts-row", style={'marginTop': '20px'}),
                            
                            # Филиал
                            html.Div([
                                html.Div([
                                    html.H3("Собрано вовремя: Филиал", 
                                           style={'color': '#333', 'marginBottom': '15px', 'fontSize': '18px', 'fontWeight': 'bold'}),
                                    dash_echarts.DashECharts(
                                        id='timely-branch-chart',
                                        option={},
                                        style={'height': '300px', 'width': '100%'}
                                    )
                                ], className='chart-card dashboard-element', style={'animationDelay': '1.0s'}),
                                html.Div([
                                    html.H3("Просрочено: Филиал", 
                                           style={'color': '#333', 'marginBottom': '15px', 'fontSize': '18px', 'fontWeight': 'bold'}),
                                    dash_echarts.DashECharts(
                                        id='delayed-branch-chart',
                                        option={},
                                        style={'height': '300px', 'width': '100%'}
                                    )
                                ], className='chart-card dashboard-element', style={'animationDelay': '1.1s'})
                            ], className="charts-row", style={'marginTop': '20px', 'marginBottom': '20px'})
                        ])
                    ], style={'padding': '10px'})
                ]
            ),
            dcc.Tab(
                label='Штрафы',
                value='fines',
                className='custom-tab',
                selected_className='custom-tab--selected',
                children=[
                    html.Div([
                        # Фильтр по дате
                        html.Div([
                            html.Div([
                                html.H4("Фильтр по дате", style={'color': '#333', 'margin': '0', 'fontSize': '18px', 'fontWeight': 'bold'}),
                                html.Div([
                                    dcc.DatePickerRange(
                                        id='fines-date-range-picker',
                                        start_date=datetime.now() - timedelta(days=7),
                                        end_date=datetime.now(),
                                        display_format='DD.MM.YYYY',
                                        style={'marginRight': '20px', 'width': '100%'}
                                    ),
                                ], style={'display': 'flex', 'alignItems': 'center', 'marginTop': '10px'})
                            ], style={'background': 'white', 'padding': '20px', 'borderRadius': '12px', 'boxShadow': '0 4px 6px rgba(0,0,0,0.1)'})
                        ], style={'marginBottom': '25px'}),
                        
                        # Первая строка - KPI карточки для штрафов
                        html.Div([
                            html.Div([
                                html.Div("Сотрудник с наиб. кол-вом штрафов", style={'color': '#666', 'fontSize': '16px', 'marginBottom': '8px', 'textAlign': 'center'}),
                                html.Div(id="max-fines-employee-kpi", style={'color': '#B71C1C', 'fontSize': '24px', 'fontWeight': 'bold', 'marginBottom': '5px', 'textAlign': 'center'}),
                                html.Div(id="max-fines-count-kpi", style={'color': '#B71C1C', 'fontSize': '18px', 'textAlign': 'center'})
                            ], className='kpi-card dashboard-element', style={'animationDelay': '0.2s'}),
                            html.Div([
                                html.Div("Сотрудник с наиб. суммой штрафов", style={'color': '#666', 'fontSize': '16px', 'marginBottom': '8px', 'textAlign': 'center'}),
                                html.Div(id="max-amount-employee-kpi", style={'color': '#D32F2F', 'fontSize': '24px', 'fontWeight': 'bold', 'marginBottom': '5px', 'textAlign': 'center'}),
                                html.Div(id="max-amount-kpi", style={'color': '#D32F2F', 'fontSize': '18px', 'textAlign': 'center'})
                            ], className='kpi-card dashboard-element', style={'animationDelay': '0.3s'}),
                            html.Div([
                                html.Div("Количество штрафов за период", style={'color': '#666', 'fontSize': '16px', 'marginBottom': '8px', 'textAlign': 'center'}),
                                html.Div(id="total-fines-kpi", style={'color': '#F44336', 'fontSize': '36px', 'fontWeight': 'bold', 'marginBottom': '5px', 'textAlign': 'center'}),
                                html.Div(id="total-fines-trend", style={'color': '#F44336', 'fontSize': '14px', 'textAlign': 'center'})
                            ], className='kpi-card dashboard-element', style={'animationDelay': '0.4s'}),
                            html.Div([
                                html.Div("Средняя сумма штрафа", style={'color': '#666', 'fontSize': '16px', 'marginBottom': '8px', 'textAlign': 'center'}),
                                html.Div(id="avg-fine-amount-kpi", style={'color': '#E57373', 'fontSize': '36px', 'fontWeight': 'bold', 'marginBottom': '5px', 'textAlign': 'center'}),
                                html.Div(id="avg-fine-trend", style={'color': '#E57373', 'fontSize': '14px', 'textAlign': 'center'})
                            ], className='kpi-card dashboard-element', style={'animationDelay': '0.5s'})
                        ], className="kpi-row"),
                        
                        # Вторая строка - структура: таблица слева, диаграммы справа
                        html.Div([
                            # Таблица слева
                            html.Div([
                                html.Div([
                                    html.H3("Штрафы по сотрудникам", 
                                           style={'color': '#333', 'margin': '0', 'fontSize': '20px', 'flex': '1', 'fontWeight': 'bold', 'padding': '20px'}),
                                ], style={
                                    'background': 'white', 
                                    'padding': '0', 
                                    'borderRadius': '12px 12px 0 0', 
                                    'margin': '0'
                                }),
                                html.Div([
                                    html.Table([
                                        html.Thead(html.Tr([
                                            html.Th('Сотрудник', style={'color': '#666', 'padding': '12px', 'textAlign': 'left', 'fontSize': '14px', 'borderBottom': '2px solid #eee', 'background': '#f8f9fa'}),
                                            html.Th('Кол-во штрафов', style={'color': '#666', 'padding': '12px', 'textAlign': 'left', 'fontSize': '14px', 'borderBottom': '2px solid #eee', 'background': '#f8f9fa'}),
                                            html.Th('Сумма штрафов', style={'color': '#666', 'padding': '12px', 'textAlign': 'left', 'fontSize': '14px', 'borderBottom': '2px solid #eee', 'background': '#f8f9fa'})
                                        ])),
                                        html.Tbody(id='fines-table-body')
                                    ], style={'width': '100%', 'borderCollapse': 'collapse'})
                                ], className="table-container", style={'height': '500px', 'overflowY': 'auto', 'borderRadius': '0 0 12px 12px'})
                            ], className="left-panel dashboard-element", style={'animationDelay': '0.6s', 'width': '40%'}),
                            
                            # Диаграммы справа вертикально
                            html.Div([
                                # Первая диаграмма - круговая
                                html.Div([
                                    html.Div([
                                        dash_echarts.DashECharts(
                                            id='fines-pie-chart',
                                            option={},
                                            style={'height': '350px', 'width': '100%'}
                                        )
                                    ], className='chart-card dashboard-element', style={'animationDelay': '0.7s', 'height': '400px'})
                                ]),
                                
                                # Вторая диаграмма - столбчатая
                                html.Div([
                                    html.Div([
                                        dash_echarts.DashECharts(
                                            id='fines-amount-chart',
                                            option={},
                                            style={'height': '350px', 'width': '100%'}
                                        )
                                    ], className='chart-card dashboard-element', style={'animationDelay': '0.8s', 'height': '400px', 'marginTop': '20px'})
                                ])
                            ], className="right-panel dashboard-element", style={'animationDelay': '0.7s', 'width': '60%', 'display': 'flex', 'flexDirection': 'column'})
                        ], className="main-content", style={'display': 'flex', 'gap': '20px', 'minHeight': '900px'})
                    ], style={'padding': '10px'})
                ]
            ),
            dcc.Tab(
                label='Сравнение смен',
                value='shift-comparison',
                className='custom-tab',
                selected_className='custom-tab--selected',
                children=[
                    html.Div([
                        # KPI карточки для сравнения смен
                        html.Div([
                            html.Div([
                                html.Div("Лучшая смена по выработке", style={'color': '#666', 'fontSize': '16px', 'marginBottom': '8px', 'textAlign': 'center'}),
                                html.Div(id="best-shift-productivity", style={'color': '#4CAF50', 'fontSize': '24px', 'fontWeight': 'bold', 'marginBottom': '5px', 'textAlign': 'center'}),
                                html.Div(id="best-shift-productivity-value", style={'color': '#4CAF50', 'fontSize': '18px', 'textAlign': 'center'})
                            ], className='kpi-card dashboard-element', style={'animationDelay': '0.2s'}),
                            html.Div([
                                html.Div("Лучшая смена по точности", style={'color': '#666', 'fontSize': '16px', 'marginBottom': '8px', 'textAlign': 'center'}),
                                html.Div(id="best-shift-accuracy", style={'color': '#2196F3', 'fontSize': '24px', 'fontWeight': 'bold', 'marginBottom': '5px', 'textAlign': 'center'}),
                                html.Div(id="best-shift-accuracy-value", style={'color': '#2196F3', 'fontSize': '18px', 'textAlign': 'center'})
                            ], className='kpi-card dashboard-element', style={'animationDelay': '0.3s'}),
                            html.Div([
                                html.Div("Лучшая смена по безопасности", style={'color': '#666', 'fontSize': '16px', 'marginBottom': '8px', 'textAlign': 'center'}),
                                html.Div(id="best-shift-safety", style={'color': '#2e7d32', 'fontSize': '24px', 'fontWeight': 'bold', 'marginBottom': '5px', 'textAlign': 'center'}),
                                html.Div(id="best-shift-safety-value", style={'color': '#2e7d32', 'fontSize': '18px', 'textAlign': 'center'})
                            ], className='kpi-card dashboard-element', style={'animationDelay': '0.4s'}),
                            html.Div([
                                html.Div("Лучшая смена по эффективности", style={'color': '#666', 'fontSize': '16px', 'marginBottom': '8px', 'textAlign': 'center'}),
                                html.Div(id="best-shift-efficiency", style={'color': '#FF9800', 'fontSize': '24px', 'fontWeight': 'bold', 'marginBottom': '5px', 'textAlign': 'center'}),
                                html.Div(id="best-shift-efficiency-value", style={'color': '#FF9800', 'fontSize': '18px', 'textAlign': 'center'})
                            ], className='kpi-card dashboard-element', style={'animationDelay': '0.5s'})
                        ], className="kpi-row"),
                        
                        # Основные графики сравнения
                        html.Div([
                            html.Div([
                                html.Div([
                                    html.H3("Сравнение ключевых показателей эффективности", 
                                           style={'color': '#333', 'marginBottom': '15px', 'fontSize': '18px', 'fontWeight': 'bold'}),
                                    dash_echarts.DashECharts(
                                        id='shift-comparison-chart',
                                        option={},
                                        style={'height': '400px', 'width': '100%'}
                                    )
                                ], className='chart-card dashboard-element', style={'animationDelay': '0.6s', 'height': '450px'})
                            ], className="full-width-chart"),
                            
                            html.Div([
                                html.Div([
                                    html.H3("Динамика производительности в течение смены", 
                                           style={'color': '#333', 'marginBottom': '15px', 'fontSize': '18px', 'fontWeight': 'bold'}),
                                    dash_echarts.DashECharts(
                                        id='shift-hourly-chart',
                                        option={},
                                        style={'height': '350px', 'width': '100%'}
                                    )
                                ], className='chart-card dashboard-element', style={'animationDelay': '0.7s', 'height': '400px', 'width': '48%'}),
                                html.Div([
                                    html.H3("Показатели качества работы смен", 
                                           style={'color': '#333', 'marginBottom': '15px', 'fontSize': '18px', 'fontWeight': 'bold'}),
                                    dash_echarts.DashECharts(
                                        id='shift-quality-chart',
                                        option={},
                                        style={'height': '350px', 'width': '100%'}
                                    )
                                ], className='chart-card dashboard-element', style={'animationDelay': '0.8s', 'height': '400px', 'width': '48%'})
                            ], className="charts-row", style={'display': 'flex', 'justifyContent': 'space-between', 'marginTop': '20px'}),
                            
                            html.Div([
                                html.Div([
                                    html.H3("Эффективность использования ресурсов", 
                                           style={'color': '#333', 'marginBottom': '15px', 'fontSize': '18px', 'fontWeight': 'bold'}),
                                    dash_echarts.DashECharts(
                                        id='shift-efficiency-chart',
                                        option={},
                                        style={'height': '350px', 'width': '100%'}
                                    )
                                ], className='chart-card dashboard-element', style={'animationDelay': '0.9s', 'height': '400px', 'marginTop': '20px'})
                            ], className="full-width-chart", style={'marginTop': '20px', 'marginBottom': '20px'})
                        ])
                    ], style={'padding': '10px'})
                ]
            )
        ], style={'marginBottom': '20px'})
    ], className="dashboard-container", id="dashboard-content")
], className="app-container")

# Настройка HTML шаблона
app.index_string = f'''
<!DOCTYPE html>
<html>
    <head>
        {{%metas%}}
        <title>{{%title%}}</title>
        {{%favicon%}}
        {{%css%}}
        <style>
            * {{
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }}
            .app-container {{
                background: url("data:image/png;base64,{encoded_image}") no-repeat center center fixed;
                background-size: contain;
                padding: 20px;
                min-height: 100vh;
                font-family: Arial, sans-serif;
                width: 100%;
                margin: 0;
            }}
            .dashboard-container {{
                max-width: 100%;
                margin: 0 auto;
            }}
            .dashboard-element {{
                opacity: 0;
                transform: translateY(30px);
                animation: fadeInUp 0.8s ease forwards;
            }}
            @keyframes fadeInUp {{
                to {{
                    opacity: 1;
                    transform: translateY(0);
                }}
            }}
            .header {{
                background-color: #ffd910;
                padding: 25px;
                margin-bottom: 25px;
                display: flex;
                justify-content: space-between;
                align-items: center;
                box-shadow: 0 4px 6px rgba(0,0,0,0.1);
                border-radius: 12px;
            }}
            /* Стили для вкладок */
            .custom-tab {{
                background-color: #f8f9fa;
                color: #666;
                border: 1px solid #dee2e6;
                border-bottom: none;
                padding: 15px 30px;
                font-size: 18px;
                font-weight: bold;
                border-radius: 12px 12px 0 0;
                margin-right: 5px;
                transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            }}
            .custom-tab:hover {{
                background-color: #e9ecef;
                color: #1976d2;
                transform: translateY(-2px);
            }}
            .custom-tab--selected {{
                background-color: white !important;
                color: #1976d2 !important;
                border-bottom: 3px solid #1976d2;
                box-shadow: 0 4px 12px rgba(0,0,0,0.1);
            }}
            /* Скрыть стандартные стили Dash Tabs */
            .dash-tab {{
                border: none !important;
            }}
            .dash-tabs {{
                border: none !important;
            }}
            .tab-content {{
                padding: 20px 0;
            }}
            /* Стили для DatePicker */
            .DateInput_input {{
                font-size: 14px !important;
                padding: 8px 12px !important;
                border-radius: 6px !important;
            }}
            .DateRangePickerInput {{
                border-radius: 6px !important;
                border: 1px solid #ddd !important;
            }}
            .kpi-row {{
                display: grid;
                grid-template-columns: repeat(4, 1fr);
                gap: 15px;
                margin-bottom: 25px;
            }}
            .kpi-card {{
                background: white;
                padding: 25px;
                border-radius: 12px;
                box-shadow: 0 4px 6px rgba(0,0,0,0.1);
                transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
                display: flex;
                flex-direction: column;
                justify-content: center;
                align-items: center;
                text-align: center;
            }}
            .kpi-card:hover {{
                transform: translateY(-5px) scale(1.02);
                box-shadow: 0 12px 30px rgba(0,0,0,0.15);
            }}
            .main-content {{
                display: grid;
                grid-template-columns: 1fr 1fr;
                gap: 20px;
                min-height: 560px;
            }}
            .left-panel {{
                display: flex;
                flex-direction: column;
            }}
            .table-container {{
                background: white;
                padding: 0;
                border-radius: 0 0 12px 12px;
                box-shadow: 0 4px 6px rgba(0,0,0,0.1);
                height: 520px;
                overflow: hidden;
                transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
                position: relative;
            }}
            .table-container:hover {{
                box-shadow: 0 12px 30px rgba(0,0,0,0.15);
                transform: translateY(-3px) scale(1.01);
            }}
            .table-view {{
                position: absolute;
                top: 0;
                left: 0;
                width: 100%;
                height: 100%;
                overflow-y: auto;
                opacity: 0;
                transform: translateX(50px);
                transition: all 0.5s cubic-bezier(0.4, 0, 0.2, 1);
                pointer-events: none;
            }}
            .table-view.active {{
                opacity: 1;
                transform: translateX(0);
                pointer-events: all;
                transition-delay: 0.1s;
            }}
            .table-view.slide-out-left {{
                opacity: 0;
                transform: translateX(-50px);
                transition: all 0.5s cubic-bezier(0.4, 0, 0.2, 1);
            }}
            .table-view.slide-out-right {{
                opacity: 0;
                transform: translateX(50px);
                transition: all 0.5s cubic-bezier(0.4, 0, 0.2, 1);
            }}
            .nav-btn {{
                padding: 8px 16px;
                border: 1px solid #ddd;
                background: white;
                color: #666;
                cursor: pointer;
                border-radius: 6px;
                font-size: 16px;
                font-weight: bold;
                transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
                width: 40px;
                height: 40px;
                display: flex;
                align-items: center;
                justify-content: center;
            }}
            .nav-btn:hover {{
                background: #f8f9fa;
                border-color: #1976d2;
                color: #1976d2;
                transform: scale(1.1);
                box-shadow: 0 4px 12px rgba(25, 118, 210, 0.2);
            }}
            .table-container table tbody tr {{
                transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            }}
            .table-container table tbody tr:hover {{
                background-color: #f8f9fa;
                transform: scale(1.02);
                box-shadow: 0 4px 12px rgba(0,0,0,0.1);
            }}
            .right-panel {{
                display: flex;
                flex-direction: column;
                gap: 20px;
            }}
            .charts-row {{
                display: grid;
                grid-template-columns: 1fr 1fr;
                gap: 20px;
                height: 320px;
            }}
            .chart-card {{
                background: white;
                padding: 20px;
                border-radius: 12px;
                box-shadow: 0 4px 6px rgba(0,0,0,0.1);
                transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            }}
            .chart-card:hover {{
                transform: translateY(-5px) scale(1.02);
                box-shadow: 0 12px 30px rgba(0,0,0,0.15);
            }}
            .status-orders-card {{
                margin-top: 10px;
                height: 350px;
            }}
            .analytics-kpi-row {{
                display: grid;
                grid-template-columns: repeat(4, 1fr);
                gap: 15px;
                margin-bottom: 25px;
            }}
            .analytics-kpi-card {{
                background: white;
                padding: 20px;
                border-radius: 12px;
                box-shadow: 0 4px 6px rgba(0,0,0,0.1);
                transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
                display: flex;
                flex-direction: column;
                justify-content: center;
                align-items: center;
                text-align: center;
            }}
            .analytics-kpi-card:hover {{
                transform: translateY(-3px) scale(1.02);
                box-shadow: 0 8px 25px rgba(0,0,0,0.15);
            }}
            .analytics-content-row {{
                display: grid;
                grid-template-columns: 1fr 1fr;
                gap: 20px;
                height: 650px;
            }}
            .analytics-left-column,
            .analytics-right-column {{
                display: flex;
                flex-direction: column;
                gap: 20px;
            }}
            .analytics-chart-card {{
                background: white;
                padding: 20px;
                border-radius: 12px;
                box-shadow: 0 4px 6px rgba(0,0,0,0.1);
                transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            }}
            .analytics-chart-card:hover {{
                transform: translateY(-2px) scale(1.01);
                box-shadow: 0 6px 20px rgba(0,0,0,0.12);
            }}
            .operations-stats-table {{
                max-height: 180px;
                overflow-y: auto;
                border: 1px solid #eee;
                border-radius: 8px;
            }}
            .operations-stats-table table {{
                width: 100%;
                border-collapse: collapse;
            }}
            .operations-stats-table th {{
                background: #f8f9fa;
                padding: 10px;
                text-align: left;
                font-size: 12px;
                color: #666;
                border-bottom: 1px solid #eee;
                position: sticky;
                top: 0;
            }}
            .operations-stats-table td {{
                padding: 8px 10px;
                font-size: 12px;
                border-bottom: 1px solid #f0f0f0;
            }}
            .operations-stats-table tr:hover {{
                background-color: #f8f9fa;
            }}
            .modal-hidden {{
                position: fixed;
                top: 0;
                left: 0;
                width: 100%;
                height: 100%;
                background: rgba(0,0,0,0);
                display: flex;
                justify-content: center;
                align-items: center;
                z-index: -1;
                opacity: 0;
                transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
            }}
            .modal-visible {{
                position: fixed;
                top: 0;
                left: 0;
                width: 100%;
                height: 100%;
                background: rgba(0,0,0,0.8);
                display: flex;
                justify-content: center;
                align-items: center;
                z-index: 1000;
                opacity: 1;
                transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
            }}
            .modal-content {{
                background: white;
                border-radius: 20px;
                width: 95%;
                height: 95%;
                max-width: 95vw;
                max-height: 95vh;
                overflow: hidden;
                transform: scale(0.7) translateY(50px);
                opacity: 0;
                box-shadow: 0 25px 80px rgba(0,0,0,0.4);
                transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
            }}
            .modal-content-visible {{
                background: white;
                border-radius: 20px;
                width: 95%;
                height: 95%;
                max-width: 95vw;
                max-height: 95vh;
                overflow: hidden;
                transform: scale(1) translateY(0);
                opacity: 1;
                box-shadow: 0 25px 80px rgba(0,0,0,0.4);
                transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
            }}
            .chart-card .echarts-for-react {{
                opacity: 0;
                animation: fadeInChart 1s ease 1.5s forwards;
            }}
            @keyframes fadeInChart {{
                to {{
                    opacity: 1;
                }}
            }}
            .fines-employee-link {{
                color: #B71C1C;
                text-decoration: none;
                cursor: pointer;
                font-weight: bold;
                transition: all 0.3s ease;
            }}
            .fines-employee-link:hover {{
                color: #F44336;
                text-decoration: underline;
            }}
            /* Новые стили для полной ширины */
            .full-width-chart {{
                width: 100%;
                margin-bottom: 20px;
            }}
            /* Стили для dropdown */
            .Select-control {{
                border-radius: 6px !important;
                border: 1px solid #ddd !important;
            }}
            .Select-menu-outer {{
                border-radius: 6px !important;
                border: 1px solid #ddd !important;
            }}
        </style>
    </head>
    <body>
        {{%app_entry%}}
        <footer>
            {{%config%}}
            {{%scripts%}}
            {{%renderer%}}
        </footer>
    </body>
</html>
'''

# Callback для обработки данных штрафов
@app.callback(
    [Output("fines-data", "data"),
     Output("fines-period", "data")],
    [Input("fines-date-range-picker", "start_date"),
     Input("fines-date-range-picker", "end_date")]
)
def update_fines_data(start_date, end_date):
    """Обновление данных для вкладки штрафов"""
    if not start_date or not end_date:
        return {}, "week"
    
    period_type = get_period_type(start_date, end_date)
    fines_data = generate_fines_data(period_type)
    
    return fines_data, period_type

# Callback для обновления KPI карточек штрафов
@app.callback(
    [Output("max-fines-employee-kpi", "children"),
     Output("max-fines-count-kpi", "children"),
     Output("max-amount-employee-kpi", "children"),
     Output("max-amount-kpi", "children"),
     Output("total-fines-kpi", "children"),
     Output("total-fines-trend", "children"),
     Output("avg-fine-amount-kpi", "children"),
     Output("avg-fine-trend", "children"),
     Output("fines-table-body", "children")],
    [Input("fines-data", "data"),
     Input("fines-period", "data")]
)
def update_fines_kpi_and_table(data, period_type):
    if not data:
        return ("Нет данных", "0 шт", "Нет данных", "0 руб", "0", "", "0 руб", "", [])
    
    kpi_data = data.get('kpi_data', {})
    summary_data = data.get('summary_data', [])
    
    if period_type == 'day':
        trend = "за день"
    elif period_type == 'week':
        trend = "за неделю"
    elif period_type == 'month':
        trend = "за месяц"
    elif period_type == 'quarter':
        trend = "за квартал"
    else:
        trend = "за год"
    
    table_rows = []
    for idx, item in enumerate(sorted(summary_data, key=lambda x: x['Количество_штрафов'], reverse=True)):
        table_rows.append(
            html.Tr([
                html.Td(
                    html.A(
                        item['Сотрудник'],
                        href='#',
                        id={'type': 'fines-employee', 'index': idx},
                        className='fines-employee-link'
                    ),
                    style={'padding': '12px', 'borderBottom': '1px solid #eee', 'fontSize': '14px'}
                ),
                html.Td(str(item['Количество_штрафов']), style={'padding': '12px', 'borderBottom': '1px solid #eee', 'fontSize': '14px', 'fontWeight': 'bold', 'color': '#B71C1C'}),
                html.Td(f"{item['Сумма_штрафов']:,} руб", style={'padding': '12px', 'borderBottom': '1px solid #eee', 'fontSize': '14px', 'fontWeight': 'bold', 'color': '#D32F2F'})
            ])
        )
    
    return (
        kpi_data.get('max_fines_employee', 'Нет данных'),
        f"{kpi_data.get('max_fines_count', 0)} шт",
        kpi_data.get('max_amount_employee', 'Нет данных'),
        f"{kpi_data.get('max_amount', 0):,} руб",
        str(kpi_data.get('total_fines', 0)),
        f"{trend}",
        f"{kpi_data.get('avg_fine_amount', 0):,.0f} руб",
        f"{trend}",
        table_rows
    )

# Callback для обновления диаграмм штрафов
@app.callback(
    [Output("fines-pie-chart", "option"),
     Output("fines-amount-chart", "option")],
    [Input("fines-data", "data")]
)
def update_fines_charts(data):
    if not data or 'category_data' not in data:
        return create_fines_pie_chart({}), create_fines_amount_bar_chart({})
    
    category_data = data['category_data']
    pie_chart = create_fines_pie_chart(category_data)
    amount_chart = create_fines_amount_bar_chart(category_data)
    
    return pie_chart, amount_chart

# Callback для модального окна штрафов
@app.callback(
    [Output("fines-modal", "className"),
     Output("fines-modal-content", "className"),
     Output("fines-employee-name", "children"),
     Output("fines-count-kpi", "children"),
     Output("fines-total-kpi", "children"),
     Output("fines-avg-kpi", "children"),
     Output("fines-last-date", "children"),
     Output("fines-employee-chart", "option"),
     Output("selected-fines-employee", "data")],
    [Input("close-fines-modal", "n_clicks"),
     Input({'type': 'fines-employee', 'index': ALL}, 'n_clicks')],
    [dash.dependencies.State("selected-fines-employee", "data"),
     dash.dependencies.State("fines-data", "data")],
    prevent_initial_call=True
)
def handle_fines_modal(close_clicks, fines_clicks, selected_fines_employee, fines_data):
    ctx = dash.callback_context
    if not ctx.triggered:
        raise dash.exceptions.PreventUpdate
    
    button_id = ctx.triggered[0]['prop_id']
    
    if 'close-fines-modal' in button_id:
        return ["modal-hidden", "modal-content", "", "", "", "", "", {}, ""]
    
    if 'fines-employee' in button_id:
        triggered_input = ctx.triggered[0]
        if triggered_input['value'] is None:
            raise dash.exceptions.PreventUpdate
            
        button_data = triggered_input['prop_id'].split('.')[0]
        try:
            button_json = json.loads(button_data.replace("'", '"'))
            employee_idx = button_json['index']
            
            summary_data = fines_data.get('summary_data', [])
            sorted_summary_data = sorted(summary_data, key=lambda x: x['Количество_штрафов'], reverse=True)
            
            if 0 <= employee_idx < len(sorted_summary_data):
                employee_data = sorted_summary_data[employee_idx]
                
                fines_count = employee_data['Количество_штрафов']
                total_amount = employee_data['Сумма_штрафов']
                avg_amount = employee_data['Средний_штраф']
                
                last_date = "Нет данных"
                if employee_data['Штрафы']:
                    dates = [datetime.strptime(f['date'], '%Y-%m-%d') for f in employee_data['Штрафы']]
                    last_date = max(dates).strftime('%d.%m.%Y')
                
                employee_chart = create_employee_fines_chart(employee_data)
                
                return (
                    "modal-visible", "modal-content-visible",
                    f"Сотрудник: {employee_data['Сотрудник']}",
                    str(fines_count),
                    f"{total_amount:,} руб",
                    f"{avg_amount:,.0f} руб",
                    last_date,
                    employee_chart,
                    employee_data['Сотрудник']
                )
            else:
                empty_employee_data = {
                    'Сотрудник': f"Сотрудник #{employee_idx + 1}",
                    'Количество_штрафов': 0,
                    'Сумма_штрафов': 0,
                    'Штрафы': []
                }
                empty_chart = create_employee_fines_chart(empty_employee_data)
                
                return (
                    "modal-visible", "modal-content-visible",
                    f"Сотрудник: {empty_employee_data['Сотрудник']}",
                    "0",
                    "0 руб",
                    "0 руб",
                    "Нет данных",
                    empty_chart,
                    empty_employee_data['Сотрудник']
                )
        except Exception as e:
            print(f"Error opening fines modal: {e}")
            raise dash.exceptions.PreventUpdate
    
    raise dash.exceptions.PreventUpdate

# Callback для обработки данных своевременности
@app.callback(
    [Output("timeliness-data", "data"),
     Output("timeliness-period", "data")],
    [Input("date-range-picker", "start_date"),
     Input("date-range-picker", "end_date")]
)
def update_timeliness_data(start_date, end_date):
    """Обновление данных для вкладки своевременности"""
    if not start_date or not end_date:
        return {}, "week"
    
    period_type = get_period_type(start_date, end_date)
    
    arrival_data = generate_arrival_data(period_type)
    order_data = generate_order_data(period_type)
    
    timely_arrivals = sum(item['Своевременно'] for item in arrival_data)
    delayed_arrivals = sum(item['Просрочено'] for item in arrival_data)
    
    timely_orders = sum(sum(item['Своевременно'] for item in order_data[ot]) for ot in ['Ювелс', 'Клиент', 'Филиал'])
    delayed_orders = sum(sum(item['Просрочено'] for item in order_data[ot]) for ot in ['Ювелс', 'Клиент', 'Филиал'])
    
    data = {
        'arrival_data': arrival_data,
        'order_data': order_data,
        'kpi': {
            'timely_arrivals': timely_arrivals,
            'delayed_arrivals': delayed_arrivals,
            'timely_orders': timely_orders,
            'delayed_orders': delayed_orders
        }
    }
    
    return data, period_type

# Callback для обновления KPI карточек своевременности
@app.callback(
    [Output("timely-arrivals-kpi", "children"),
     Output("timely-orders-kpi", "children"),
     Output("delayed-arrivals-kpi", "children"),
     Output("delayed-orders-kpi", "children"),
     Output("timely-arrivals-trend", "children"),
     Output("timely-orders-trend", "children"),
     Output("delayed-arrivals-trend", "children"),
     Output("delayed-orders-trend", "children")],
    [Input("timeliness-data", "data"),
     Input("timeliness-period", "data")]
)
def update_kpi_cards(data, period_type):
    if not data:
        return "0", "0", "0", "0", "", "", "", ""
    
    kpi = data.get('kpi', {})
    
    if period_type == 'day':
        arrivals_trend = "↗ за последние 24ч"
        orders_trend = "↗ за последние 24ч"
    elif period_type == 'week':
        arrivals_trend = "↗ с прошлой недели"
        orders_trend = "↗ с прошлой недели"
    elif period_type == 'month':
        arrivals_trend = "↗ с прошлого месяца"
        orders_trend = "↗ с прошлого месяца"
    elif period_type == 'quarter':
        arrivals_trend = "↗ с прошлого квартала"
        orders_trend = "↗ с прошлого квартала"
    else:
        arrivals_trend = "↗ с прошлого года"
        orders_trend = "↗ с прошлого года"
    
    return (
        str(kpi.get('timely_arrivals', 0)),
        str(kpi.get('timely_orders', 0)),
        str(kpi.get('delayed_arrivals', 0)),
        str(kpi.get('delayed_orders', 0)),
        arrivals_trend,
        orders_trend,
        "↘ с предыдущего периода",
        "↘ с предыдущего периода"
    )

# Callback для обновления диаграмм заказов Ювелс
@app.callback(
    [Output("timely-yuvels-chart", "option"),
     Output("delayed-yuvels-chart", "option")],
    [Input("timeliness-data", "data"),
     Input("timeliness-period", "data")]
)
def update_yuvels_charts(data, period_type):
    if not data or 'order_data' not in data:
        return {}, {}
    
    order_data = data['order_data']
    yuvels_data = order_data.get('Ювелс', [])
    
    timely_chart = create_timeliness_chart(
        yuvels_data,
        "Собрано вовремя: Ювелс",
        "33, 150, 243"
    )
    
    delayed_chart = create_delayed_chart(
        yuvels_data,
        "Просрочено: Ювелс",
        "255, 152, 0"
    )
    
    return timely_chart, delayed_chart

# Callback для обновления диаграмм заказов Клиент
@app.callback(
    [Output("timely-client-chart", "option"),
     Output("delayed-client-chart", "option")],
    [Input("timeliness-data", "data"),
     Input("timeliness-period", "data")]
)
def update_client_charts(data, period_type):
    if not data or 'order_data' not in data:
        return {}, {}
    
    order_data = data['order_data']
    client_data = order_data.get('Клиент', [])
    
    timely_chart = create_timeliness_chart(
        client_data,
        "Собрано вовремя: Клиент",
        "156, 39, 176"
    )
    
    delayed_chart = create_delayed_chart(
        client_data,
        "Просрочено: Клиент",
        "0, 188, 212"
    )
    
    return timely_chart, delayed_chart

# Callback для обновления диаграмм заказов Филиал
@app.callback(
    [Output("timely-branch-chart", "option"),
     Output("delayed-branch-chart", "option")],
    [Input("timeliness-data", "data"),
     Input("timeliness-period", "data")]
)
def update_branch_charts(data, period_type):
    if not data or 'order_data' not in data:
        return {}, {}
    
    order_data = data['order_data']
    branch_data = order_data.get('Филиал', [])
    
    timely_chart = create_timeliness_chart(
        branch_data,
        "Собрано вовремя: Филиал",
        "0, 150, 136"
    )
    
    delayed_chart = create_delayed_chart(
        branch_data,
        "Просрочено: Филиал",
        "233, 30, 99"
    )
    
    return timely_chart, delayed_chart

# Callback для переключения таблиц
@app.callback(
    [Output("table-all-employees", "className"),
     Output("table-top-best", "className"),
     Output("table-top-worst", "className"),
     Output("table-title", "children"),
     Output("current-table-view", "data")],
    [Input("prev-table", "n_clicks"),
     Input("next-table", "n_clicks")],
    [dash.dependencies.State("current-table-view", "data")],
    prevent_initial_call=True
)
def switch_table_view(prev_clicks, next_clicks, current_view):
    ctx = dash.callback_context
    if not ctx.triggered:
        raise dash.exceptions.PreventUpdate
    button_id = ctx.triggered[0]['prop_id'].split('.')[0]
    views = ["all", "best", "worst"]
    titles = ["Все сотрудники", "Топ-5 лучших", "Топ-5 худших"]
    current_index = views.index(current_view) if current_view in views else 0
    if button_id == "next-table":
        current_index = (current_index + 1) % len(views)
        animation_class_current = "table-view slide-out-left"
        animation_class_new = "table-view active"
    elif button_id == "prev-table":
        current_index = (current_index - 1) % len(views)
        animation_class_current = "table-view slide-out-right"
        animation_class_new = "table-view active"
    else:
        animation_class_current = "table-view"
        animation_class_new = "table-view active"
    new_view = views[current_index]
    new_title = titles[current_index]
    classes = ["table-view"] * 3
    for i in range(len(views)):
        if i == current_index:
            classes[i] = animation_class_new
        elif classes[i] == "table-view active":
            classes[i] = animation_class_current
    return classes[0], classes[1], classes[2], new_title, new_view

# Callback для аналитического модального окна
@app.callback(
    [Output("analytics-modal", "className"),
     Output("analytics-modal-content", "className"),
     Output("analytics-employee-name", "children"),
     Output("selected-analytics-employee", "data"),
     Output("total-operations-kpi", "children"),
     Output("orders-completed-kpi", "children"),
     Output("work-time-kpi", "children"),
     Output("idle-time-kpi", "children"),
     Output("operations-type-chart", "option"),
     Output("time-distribution-chart", "option"),
     Output("time-intervals-chart", "option"),
     Output("order-types-chart", "option"),
     Output("operations-stats-table", "children")],
    [Input("close-analytics-modal", "n_clicks"),
     Input({'type': 'best-employee', 'index': ALL}, 'n_clicks'),
     Input({'type': 'worst-employee', 'index': ALL}, 'n_clicks'),
     Input({'type': 'employee', 'index': ALL}, 'n_clicks')],
    [dash.dependencies.State("selected-analytics-employee", "data")],
    prevent_initial_call=True
)
def handle_analytics_modal(close_clicks, best_clicks, worst_clicks, employee_clicks, selected_analytics_employee):
    ctx = dash.callback_context
    if not ctx.triggered:
        raise dash.exceptions.PreventUpdate
    
    button_id = ctx.triggered[0]['prop_id']
    
    if 'close-analytics-modal' in button_id:
        return ["modal-hidden", "modal-content", "", "", "", "", "", "", {}, {}, {}, {}, []]
    
    employee_name = ""
    
    if 'best-employee' in button_id:
        triggered_input = ctx.triggered[0]
        if triggered_input['value'] is None:
            raise dash.exceptions.PreventUpdate
            
        button_data = triggered_input['prop_id'].split('.')[0]
        try:
            button_json = json.loads(button_data.replace("'", '"'))
            if button_json['type'] == 'best-employee':
                employee_idx = button_json['index']
                employee_name = top_5_best.iloc[employee_idx]['Сотрудник']
        except Exception as e:
            print(f"Error in best-employee modal: {e}")
            raise dash.exceptions.PreventUpdate
            
    elif 'worst-employee' in button_id:
        triggered_input = ctx.triggered[0]
        if triggered_input['value'] is None:
            raise dash.exceptions.PreventUpdate
            
        button_data = triggered_input['prop_id'].split('.')[0]
        try:
            button_json = json.loads(button_data.replace("'", '"'))
            if button_json['type'] == 'worst-employee':
                employee_idx = button_json['index']
                employee_name = top_5_worst.iloc[employee_idx]['Сотрудник']
        except Exception as e:
            print(f"Error in worst-employee modal: {e}")
            raise dash.exceptions.PreventUpdate
            
    elif 'employee' in button_id:
        triggered_input = ctx.triggered[0]
        if triggered_input['value'] is None:
            raise dash.exceptions.PreventUpdate
            
        button_data = triggered_input['prop_id'].split('.')[0]
        try:
            button_json = json.loads(button_data.replace("'", '"'))
            if button_json['type'] == 'employee':
                employee_idx = button_json['index']
                employee_name = employees[employee_idx]
        except Exception as e:
            print(f"Error in employee modal: {e}")
            raise dash.exceptions.PreventUpdate
    
    if employee_name:
        analytics_data = employee_analytics_data[employee_name]
        ops_data = employee_operations_detail[employee_name]
        
        total_operations = sum(ops_data.values())
        orders_completed = analytics_data['orders_completed']
        work_time_minutes = analytics_data['total_work_time']
        idle_time_minutes = analytics_data['idle_time']
        
        work_time_formatted = f"{work_time_minutes // 60}ч {work_time_minutes % 60}м"
        idle_time_formatted = f"{idle_time_minutes}м ({(idle_time_minutes/work_time_minutes*100):.1f}%)"
        
        operations_chart = create_operations_type_chart(employee_name)
        time_distribution_pie = create_time_distribution_pie_echarts(analytics_data['active_time'], analytics_data['idle_time'])
        time_intervals_bar = create_time_intervals_bar_echarts(analytics_data['time_intervals'])
        order_types_bar = create_order_types_bar_echarts(analytics_data['order_type_counts'])
        
        operations_stats = analytics_data['operations_stats']
        stats_table = html.Table([
            html.Thead(html.Tr([
                html.Th('Тип операции', style={'width': '40%'}),
                html.Th('Кол-во', style={'width': '15%'}),
                html.Th('Ср. время', style={'width': '20%'}),
                html.Th('Общее время', style={'width': '25%'})
            ])),
            html.Tbody([
                html.Tr([
                    html.Td(stat['type'], style={'fontSize': '11px'}),
                    html.Td(str(stat['count']), style={'textAlign': 'center', 'fontWeight': 'bold', 'fontSize': '11px'}),
                    html.Td(f"{stat['avg_time']} мин", style={'textAlign': 'center', 'fontSize': '11px'}),
                    html.Td(f"{stat['total_time']} мин", style={'textAlign': 'center', 'fontSize': '11px'})
                ]) for stat in operations_stats
            ])
        ], style={'width': '100%', 'borderCollapse': 'collapse'})
        
        return [
            "modal-visible", "modal-content-visible", 
            f"Сотрудник: {employee_name}", 
            employee_name,
            str(total_operations),
            str(orders_completed),
            work_time_formatted,
            idle_time_formatted,
            operations_chart,
            time_distribution_pie,
            time_intervals_bar,
            order_types_bar,
            stats_table
        ]
    
    raise dash.exceptions.PreventUpdate

# Callback для обновления данных и графиков сравнения смен
@app.callback(
    [Output("best-shift-productivity", "children"),
     Output("best-shift-productivity-value", "children"),
     Output("best-shift-accuracy", "children"),
     Output("best-shift-accuracy-value", "children"),
     Output("best-shift-safety", "children"),
     Output("best-shift-safety-value", "children"),
     Output("best-shift-efficiency", "children"),
     Output("best-shift-efficiency-value", "children"),
     Output("shift-comparison-chart", "option"),
     Output("shift-hourly-chart", "option"),
     Output("shift-quality-chart", "option"),
     Output("shift-efficiency-chart", "option")],
    [Input("shift-comparison-data", "data")]
)
def update_shift_comparison(data):
    if not data:
        return "", "", "", "", "", "", "", "", {}, {}, {}, {}
    
    metrics_data = data['metrics']
    
    # Определяем лучшие смены по разным показателям
    best_shift_productivity = max(metrics_data.items(), 
                                key=lambda x: x[1]['Средняя выработка на сотрудника (опер/час)'])
    best_shift_accuracy = max(metrics_data.items(), 
                            key=lambda x: x[1]['Точность комплектации (%)'])
    best_shift_safety = max(metrics_data.items(), 
                          key=lambda x: x[1]['Показатель безопасности (дней без происшествий)'])
    best_shift_efficiency = max(metrics_data.items(), 
                              key=lambda x: x[1]['Коэффициент использования оборудования (%)'])
    
    # Создаем графики
    comparison_chart = create_shift_comparison_chart(data)
    hourly_chart = create_shift_hourly_chart(data)
    quality_chart = create_shift_quality_chart(data)
    efficiency_chart = create_shift_efficiency_chart(data)
    
    return (
        best_shift_productivity[0].split(' ')[0],  # Только "Смена A"
        f"{best_shift_productivity[1]['Средняя выработка на сотрудника (опер/час)']} опер/час",
        best_shift_accuracy[0].split(' ')[0],
        f"{best_shift_accuracy[1]['Точность комплектации (%)']}%",
        best_shift_safety[0].split(' ')[0],
        f"{best_shift_safety[1]['Показатель безопасности (дней без происшествий)']} дней",
        best_shift_efficiency[0].split(' ')[0],
        f"{best_shift_efficiency[1]['Коэффициент использования оборудования (%)']}%",
        comparison_chart,
        hourly_chart,
        quality_chart,
        efficiency_chart
    )

if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=8050)