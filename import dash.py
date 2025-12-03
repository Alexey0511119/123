import dash
from dash import dcc, html, Input, Output
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

# Генерация тестовых данных
np.random.seed(42)
random.seed(42)

# Сотрудники
employees = ['Иванов А.И.', 'Петрова С.В.', 'Сидоров Д.К.', 'Козлова М.П.', 
            'Васильев Р.Н.', 'Николаева Т.С.', 'Федоров П.М.', 'Орлова Е.В.']

# Данные по производительности
performance_data = []
for emp in employees:
    total_ops = random.randint(80, 150)
    avg_time = round(random.uniform(1.2, 3.5), 1)
    earnings = random.randint(8000, 20000)
    performance_data.append({
        'Сотрудник': emp,
        'Общее_кол_операций': total_ops,
        'Ср_время_на_операцию': avg_time,
        'Заработок': earnings
    })

df_performance = pd.DataFrame(performance_data)

# Данные по исполнению заказов
order_types = ['Ювелс', 'Клиент', 'Филиал']
order_data = []
for order_type in order_types:
    total = random.randint(50, 100)
    on_time = random.randint(int(total*0.85), int(total*0.98))
    delayed = total - on_time
    order_data.append({
        'Тип_заказа': order_type,
        'Вовремя': on_time,
        'Просрочено': delayed
    })

df_orders = pd.DataFrame(order_data)

# Данные по просрочкам клиентов
client_delays = {
    'Канал': ['Самовывоз', 'Доставка'],
    'Количество': [random.randint(3, 8), random.randint(5, 12)]
}

# Данные по приемке
receiving_data = {
    'Вовремя': 45,
    'Просрочено': 3,
    'Ср_время_приемки': 1.5
}

# Данные по времени приемки по часам
hours = list(range(8, 19))
receiving_times = [1.2 + 0.3 * np.sin((h-8)/3) + random.uniform(-0.2, 0.2) for h in hours]
df_receiving_times = pd.DataFrame({'Час': hours, 'Время_приемки': receiving_times})

# Создание дашборда
app = dash.Dash(__name__)

app.layout = html.Div([
    # Шапка
    html.Div([
        html.H1(f"Оперативная сводка на {datetime.now().strftime('%d.%m.%Y')}", 
                style={'color': 'white', 'margin-bottom': '0px'}),
        html.Div(id='live-time', style={'color': '#ccc', 'font-size': '18px'})
    ], style={'background': '#1e2130', 'padding': '20px', 'border-radius': '10px', 'margin-bottom': '20px'}),
    
    # Основной контент - две колонки
    html.Div([
        # Левая колонка
        html.Div([
            # Блок 1: Производительность сотрудников
            html.Div([
                html.H3("Производительность сотрудников", style={'color': 'white'}),
                html.Div(id='performance-table')
            ], style={'background': '#252a40', 'padding': '15px', 'border-radius': '10px', 'margin-bottom': '20px'}),
            
            # Блок 4: Топы сотрудников
            html.Div([
                html.H3("Рейтинг сотрудников", style={'color': 'white'}),
                html.Div([
                    html.Div([
                        html.H4("ТОП-5", style={'color': 'white', 'background': '#2e7d32', 'padding': '10px', 'border-radius': '5px'}),
                        html.Div(id='top-5-list')
                    ], style={'flex': 1, 'margin-right': '10px'}),
                    html.Div([
                        html.H4("АНТИ-ТОП-5", style={'color': 'white', 'background': '#d32f2f', 'padding': '10px', 'border-radius': '5px'}),
                        html.Div(id='bottom-5-list')
                    ], style={'flex': 1, 'margin-left': '10px'})
                ], style={'display': 'flex'})
            ], style={'background': '#252a40', 'padding': '15px', 'border-radius': '10px'})
        ], style={'flex': 1, 'margin-right': '10px'}),
        
        # Правая колонка
        html.Div([
            # Блок 2: Исполнение заказов
            html.Div([
                html.H3("Исполнение заказов", style={'color': 'white'}),
                dcc.Graph(id='order-charts')
            ], style={'background': '#252a40', 'padding': '15px', 'border-radius': '10px', 'margin-bottom': '20px'}),
            
            # Блок 3: Приемка
            html.Div([
                html.H3("Своевременность приемки", style={'color': 'white'}),
                html.Div([
                    html.Div([
                        html.Div([
                            html.Div(f"{receiving_data['Вовремя']}", style={'font-size': '32px', 'color': '#4caf50', 'font-weight': 'bold'}),
                            html.Div("Приемок вовремя", style={'color': '#ccc'})
                        ], style={'text-align': 'center', 'padding': '20px', 'background': '#2a2f45', 'border-radius': '10px', 'margin-right': '10px'}),
                        html.Div([
                            html.Div(f"{receiving_data['Просрочено']}", style={'font-size': '32px', 'color': '#f44336', 'font-weight': 'bold'}),
                            html.Div("Приемок просрочено", style={'color': '#ccc'})
                        ], style={'text-align': 'center', 'padding': '20px', 'background': '#2a2f45', 'border-radius': '10px', 'margin-left': '10px'})
                    ], style={'display': 'flex', 'justify-content': 'space-between', 'margin-bottom': '20px'}),
                    dcc.Graph(
                        figure=px.line(df_receiving_times, x='Час', y='Время_приемки', 
                                      title='Среднее время приемки по часам',
                                      color_discrete_sequence=['#ffa726'])
                        .update_layout(
                            plot_bgcolor='#252a40',
                            paper_bgcolor='#252a40',
                            font_color='white',
                            title_font_color='white'
                        )
                    )
                ])
            ], style={'background': '#252a40', 'padding': '15px', 'border-radius': '10px', 'margin-bottom': '20px'}),
            
            # Блок 5: Заработок
            html.Div([
                html.H3("Заработок сотрудников за смену", style={'color': 'white'}),
                dcc.Graph(id='earnings-chart')
            ], style={'background': '#252a40', 'padding': '15px', 'border-radius': '10px'})
        ], style={'flex': 1, 'margin-left': '10px'})
    ], style={'display': 'flex'})
], style={'background': '#1e2130', 'padding': '20px', 'min-height': '100vh', 'font-family': 'Arial, sans-serif'})

# Колбэки для обновления данных
@app.callback(
    [Output('performance-table', 'children'),
     Output('top-5-list', 'children'),
     Output('bottom-5-list', 'children'),
     Output('order-charts', 'figure'),
     Output('earnings-chart', 'figure'),
     Output('live-time', 'children')],
    Input('live-time', 'id')
)
def update_dashboard(_):
    # Таблица производительности
    max_ops = df_performance['Общее_кол_операций'].max()
    performance_table = html.Table([
        html.Thead(html.Tr([
            html.Th('Сотрудник', style={'color': 'white', 'padding': '10px', 'text-align': 'left'}),
            html.Th('Общее кол-во операций', style={'color': 'white', 'padding': '10px', 'text-align': 'left'}),
            html.Th('Ср. время на операцию (мин)', style={'color': 'white', 'padding': '10px', 'text-align': 'left'})
        ])),
        html.Tbody([
            html.Tr([
                html.Td(row['Сотрудник'], style={'color': 'white', 'padding': '8px', 'border-bottom': '1px solid #444'}),
                html.Td([
                    html.Div(f"{row['Общее_кол_операций']}"),
                    html.Div(
                        style={
                            'width': f"{(row['Общее_кол_операций']/max_ops)*100}%",
                            'height': '10px',
                            'background': '#4caf50',
                            'border-radius': '5px',
                            'margin-top': '5px'
                        }
                    )
                ], style={'padding': '8px', 'border-bottom': '1px solid #444'}),
                html.Td(
                    f"{row['Ср_время_на_операцию']}",
                    style={
                        'color': '#4caf50' if row['Ср_время_на_операцию'] <= 2.0 else '#ffa726' if row['Ср_время_на_операцию'] <= 2.8 else '#f44336',
                        'padding': '8px',
                        'border-bottom': '1px solid #444',
                        'font-weight': 'bold'
                    }
                )
            ]) for _, row in df_performance.iterrows()
        ])
    ], style={'width': '100%', 'border-collapse': 'collapse'})
    
    # Топ-5 и Анти-Топ-5
    top_5 = df_performance.nlargest(5, 'Заработок')
    bottom_5 = df_performance.nsmallest(5, 'Заработок')
    
    top_5_list = html.Ul([
        html.Li(f"{row['Сотрудник']}: {row['Заработок']:,} руб", 
                style={'color': 'white', 'padding': '5px', 'margin': '5px 0'})
        for _, row in top_5.iterrows()
    ], style={'list-style': 'none', 'padding': '0'})
    
    bottom_5_list = html.Ul([
        html.Li(f"{row['Сотрудник']}: {row['Заработок']:,} руб", 
                style={'color': 'white', 'padding': '5px', 'margin': '5px 0'})
        for _, row in bottom_5.iterrows()
    ], style={'list-style': 'none', 'padding': '0'})
    
    # Графики исполнения заказов
    order_fig = go.Figure()
    
    # Grouped bar chart
    order_fig.add_trace(go.Bar(
        name='Вовремя',
        x=df_orders['Тип_заказа'],
        y=df_orders['Вовремя'],
        marker_color='#4caf50'
    ))
    
    order_fig.add_trace(go.Bar(
        name='Просрочено',
        x=df_orders['Тип_заказа'],
        y=df_orders['Просрочено'],
        marker_color='#f44336'
    ))
    
    order_fig.update_layout(
        barmode='group',
        plot_bgcolor='#252a40',
        paper_bgcolor='#252a40',
        font_color='white',
        showlegend=True,
        height=300
    )
    
    # График заработка
    earnings_fig = px.bar(df_performance.sort_values('Заработок'), 
                         y='Сотрудник', x='Заработок',
                         title='',
                         orientation='h',
                         color='Заработок',
                         color_continuous_scale='Viridis')
    
    earnings_fig.update_layout(
        plot_bgcolor='#252a40',
        paper_bgcolor='#252a40',
        font_color='white',
        showlegend=False,
        height=300
    )
    
    # Текущее время
    current_time = f"Текущее время: {datetime.now().strftime('%H:%M:%S')}"
    
    return performance_table, top_5_list, bottom_5_list, order_fig, earnings_fig, current_time

if __name__ == '__main__':
    app.run_server(debug=True, host='127.0.0.1', port=8050)