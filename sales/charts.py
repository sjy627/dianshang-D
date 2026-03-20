"""
可视化图表生成模块
使用matplotlib和plotly生成图表
"""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
import io
import base64
import os
from django.conf import settings

plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

sns.set_style("whitegrid")
sns.set_palette("husl")


class ChartGenerator:
    """图表生成器"""
    
    @staticmethod
    def fig_to_base64(fig):
        """将matplotlib图表转换为base64字符串"""
        buf = io.BytesIO()
        fig.savefig(buf, format='png', dpi=100, bbox_inches='tight', facecolor='white')
        buf.seek(0)
        img_base64 = base64.b64encode(buf.read()).decode('utf-8')
        plt.close(fig)
        return img_base64
    
    @staticmethod
    def plotly_to_html(fig):
        """将plotly图表转换为HTML"""
        return fig.to_html(include_plotlyjs=False, full_html=False)
    
    @classmethod
    def generate_sales_trend_chart(cls, data, title='销售趋势图'):
        """
        生成销售趋势折线图
        data: [{'period': '2024-01', 'sales': 1000, 'orders': 50}, ...]
        """
        if not data:
            return None, None
        
        df = pd.DataFrame(data)
        
        fig, ax1 = plt.subplots(figsize=(12, 6))
        
        color1 = '#2E86AB'
        ax1.set_xlabel('时间')
        ax1.set_ylabel('销售额 (元)', color=color1)
        line1 = ax1.plot(df['period'], df['sales'], color=color1, linewidth=2, marker='o', markersize=4, label='销售额')
        ax1.tick_params(axis='y', labelcolor=color1)
        ax1.tick_params(axis='x', rotation=45)
        
        ax2 = ax1.twinx()
        color2 = '#E94F37'
        ax2.set_ylabel('订单数', color=color2)
        line2 = ax2.plot(df['period'], df['orders'], color=color2, linewidth=2, marker='s', markersize=4, linestyle='--', label='订单数')
        ax2.tick_params(axis='y', labelcolor=color2)
        
        lines = line1 + line2
        labels = [l.get_label() for l in lines]
        ax1.legend(lines, labels, loc='upper left')
        
        plt.title(title, fontsize=14, fontweight='bold')
        plt.tight_layout()
        
        img_base64 = cls.fig_to_base64(fig)
        
        fig_plotly = go.Figure()
        fig_plotly.add_trace(go.Scatter(
            x=df['period'], y=df['sales'],
            name='销售额', mode='lines+markers',
            line=dict(color='#2E86AB', width=2),
            yaxis='y'
        ))
        fig_plotly.add_trace(go.Scatter(
            x=df['period'], y=df['orders'],
            name='订单数', mode='lines+markers',
            line=dict(color='#E94F37', width=2, dash='dash'),
            yaxis='y2'
        ))
        fig_plotly.update_layout(
            title=title,
            xaxis_title='时间',
            yaxis=dict(title='销售额 (元)', titlefont=dict(color='#2E86AB')),
            yaxis2=dict(title='订单数', titlefont=dict(color='#E94F37'), overlaying='y', side='right'),
            hovermode='x unified',
            template='plotly_white'
        )
        
        return img_base64, fig_plotly
    
    @classmethod
    def generate_category_bar_chart(cls, data, title='商品类别销售排行'):
        """
        生成商品类别柱状图
        data: [{'category': '电子产品', 'sales': 5000, 'quantity': 100}, ...]
        """
        if not data:
            return None, None
        
        df = pd.DataFrame(data[:10])
        
        fig, ax = plt.subplots(figsize=(12, 6))
        
        colors = sns.color_palette("husl", len(df))
        bars = ax.barh(df['category'], df['sales'], color=colors)
        
        ax.set_xlabel('销售额 (元)')
        ax.set_title(title, fontsize=14, fontweight='bold')
        
        for bar, value in zip(bars, df['sales']):
            ax.text(bar.get_width() + bar.get_width() * 0.01, bar.get_y() + bar.get_height()/2,
                   f'¥{value:,.0f}', va='center', fontsize=9)
        
        plt.tight_layout()
        
        img_base64 = cls.fig_to_base64(fig)
        
        fig_plotly = go.Figure()
        fig_plotly.add_trace(go.Bar(
            y=df['category'], x=df['sales'],
            orientation='h',
            marker=dict(color=df['sales'], colorscale='Viridis'),
            text=[f'¥{v:,.0f}' for v in df['sales']],
            textposition='outside'
        ))
        fig_plotly.update_layout(
            title=title,
            xaxis_title='销售额 (元)',
            yaxis_title='商品类别',
            template='plotly_white'
        )
        
        return img_base64, fig_plotly
    
    @classmethod
    def generate_payment_pie_chart(cls, data, title='支付方式占比'):
        """
        生成支付方式饼图
        data: [{'method': 'alipay', 'sales': 5000, 'orders_pct': 35.5}, ...]
        """
        if not data:
            return None, None
        
        df = pd.DataFrame(data)
        
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
        
        colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7']
        
        ax1.pie(df['orders'], labels=df['method_name'], autopct='%1.1f%%',
               colors=colors[:len(df)], startangle=90)
        ax1.set_title('订单数占比', fontsize=12, fontweight='bold')
        
        ax2.pie(df['sales'], labels=df['method_name'], autopct='%1.1f%%',
               colors=colors[:len(df)], startangle=90)
        ax2.set_title('销售额占比', fontsize=12, fontweight='bold')
        
        plt.suptitle(title, fontsize=14, fontweight='bold')
        plt.tight_layout()
        
        img_base64 = cls.fig_to_base64(fig)
        
        fig_plotly = make_subplots(rows=1, cols=2, specs=[[{'type':'pie'}, {'type':'pie'}]],
                                   subplot_titles=('订单数占比', '销售额占比'))
        
        fig_plotly.add_trace(go.Pie(
            labels=df['method_name'], values=df['orders'],
            hole=0.4, marker=dict(colors=colors[:len(df)])
        ), row=1, col=1)
        
        fig_plotly.add_trace(go.Pie(
            labels=df['method_name'], values=df['sales'],
            hole=0.4, marker=dict(colors=colors[:len(df)])
        ), row=1, col=2)
        
        fig_plotly.update_layout(title=title, template='plotly_white')
        
        return img_base64, fig_plotly
    
    @classmethod
    def generate_province_heatmap(cls, data, title='省份销售分布热力图'):
        """
        生成省份分布热力图
        data: [{'province': '广东', 'sales': 10000, 'orders': 500}, ...]
        """
        if not data:
            return None, None
        
        df = pd.DataFrame(data[:20])
        
        fig, ax = plt.subplots(figsize=(10, 8))
        
        df_sorted = df.sort_values('sales', ascending=True)
        colors = plt.cm.YlOrRd(np.linspace(0.3, 0.9, len(df_sorted)))
        
        bars = ax.barh(df_sorted['province'], df_sorted['sales'], color=colors)
        
        ax.set_xlabel('销售额 (元)')
        ax.set_title(title, fontsize=14, fontweight='bold')
        
        for bar, value in zip(bars, df_sorted['sales']):
            ax.text(bar.get_width() + bar.get_width() * 0.01, bar.get_y() + bar.get_height()/2,
                   f'¥{value:,.0f}', va='center', fontsize=9)
        
        plt.tight_layout()
        
        img_base64 = cls.fig_to_base64(fig)
        
        fig_plotly = go.Figure()
        fig_plotly.add_trace(go.Bar(
            y=df_sorted['province'], x=df_sorted['sales'],
            orientation='h',
            marker=dict(color=df_sorted['sales'], colorscale='YlOrRd'),
            text=[f'¥{v:,.0f}' for v in df_sorted['sales']],
            textposition='outside'
        ))
        fig_plotly.update_layout(
            title=title,
            xaxis_title='销售额 (元)',
            yaxis_title='省份',
            template='plotly_white'
        )
        
        return img_base64, fig_plotly
    
    @classmethod
    def generate_hourly_chart(cls, data, title='24小时订单分布'):
        """
        生成24小时分布图
        data: [{'hour': 0, 'sales': 100, 'orders': 10}, ...]
        """
        if not data:
            return None, None
        
        df = pd.DataFrame(data)
        
        fig, ax = plt.subplots(figsize=(14, 6))
        
        colors = ['#FF6B6B' if 10 <= h <= 14 or 18 <= h <= 22 else '#4ECDC4' for h in df['hour']]
        
        ax.bar(df['hour'], df['orders'], color=colors, edgecolor='white', linewidth=0.5)
        
        ax.set_xlabel('小时')
        ax.set_ylabel('订单数')
        ax.set_title(title, fontsize=14, fontweight='bold')
        ax.set_xticks(range(24))
        ax.set_xticklabels([f'{h}:00' for h in range(24)], rotation=45)
        
        peak_hours = df.nlargest(3, 'orders')
        for _, row in peak_hours.iterrows():
            ax.annotate(f'高峰\n{int(row["orders"])}单',
                       xy=(row['hour'], row['orders']),
                       xytext=(row['hour'], row['orders'] + max(df['orders']) * 0.1),
                       ha='center', fontsize=8, color='red')
        
        plt.tight_layout()
        
        img_base64 = cls.fig_to_base64(fig)
        
        fig_plotly = go.Figure()
        fig_plotly.add_trace(go.Bar(
            x=df['hour'], y=df['orders'],
            marker=dict(color=df['orders'], colorscale='RdYlGn_r'),
            text=df['orders'],
            textposition='outside'
        ))
        fig_plotly.update_layout(
            title=title,
            xaxis_title='小时',
            yaxis_title='订单数',
            xaxis=dict(tickmode='array', tickvals=list(range(24)),
                      ticktext=[f'{h}:00' for h in range(24)]),
            template='plotly_white'
        )
        
        return img_base64, fig_plotly
    
    @classmethod
    def generate_user_value_chart(cls, data, title='用户价值分析'):
        """
        生成用户价值分析图
        data: [{'user_id': 'U001', 'total_spent': 5000, 'order_count': 10}, ...]
        """
        if not data:
            return None, None
        
        df = pd.DataFrame(data)
        
        fig, ax = plt.subplots(figsize=(10, 6))
        
        scatter = ax.scatter(df['order_count'], df['total_spent'],
                           s=df['total_spent']/10, alpha=0.6,
                           c=df['avg_order'], cmap='viridis')
        
        ax.set_xlabel('订单数')
        ax.set_ylabel('消费总额 (元)')
        ax.set_title(title, fontsize=14, fontweight='bold')
        
        plt.colorbar(scatter, label='平均客单价')
        
        plt.tight_layout()
        
        img_base64 = cls.fig_to_base64(fig)
        
        fig_plotly = px.scatter(df, x='order_count', y='total_spent',
                               size='total_spent', color='avg_order',
                               hover_data=['user_id'],
                               title=title,
                               labels={'order_count': '订单数', 'total_spent': '消费总额', 'avg_order': '平均客单价'})
        
        return img_base64, fig_plotly
    
    @classmethod
    def save_chart_to_file(cls, fig, filename):
        """保存图表到文件"""
        filepath = os.path.join(settings.MEDIA_ROOT, 'charts', filename)
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        if hasattr(fig, 'write_html'):
            fig.write_html(filepath)
        else:
            fig.savefig(filepath, dpi=150, bbox_inches='tight', facecolor='white')
            plt.close(fig)
        
        return filepath
