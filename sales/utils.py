"""
数据处理工具模块
使用pandas进行数据清洗、导入、分析
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from io import StringIO
from .models import SalesData, DataUploadRecord


class DataProcessor:
    """数据处理类"""
    
    FIELD_MAPPING = {
        '订单号': 'order_id',
        '用户ID': 'user_id',
        '商品类别': 'product_category',
        '商品名称': 'product_name',
        '下单时间': 'order_time',
        '支付金额': 'payment_amount',
        '销量': 'quantity',
        '省份': 'province',
        '支付方式': 'payment_method',
        'order_id': 'order_id',
        'user_id': 'user_id',
        'product_category': 'product_category',
        'product_name': 'product_name',
        'order_time': 'order_time',
        'payment_amount': 'payment_amount',
        'quantity': 'quantity',
        'province': 'province',
        'payment_method': 'payment_method',
    }
    
    PAYMENT_MAPPING = {
        '支付宝': 'alipay',
        '微信支付': 'wechat',
        '微信': 'wechat',
        '银行卡': 'bank',
        '货到付款': 'cash',
        '现金': 'cash',
        '其他': 'other',
        'alipay': 'alipay',
        'wechat': 'wechat',
        'bank': 'bank',
        'cash': 'cash',
        'other': 'other',
    }
    
    @classmethod
    def process_uploaded_file(cls, uploaded_file):
        """
        处理上传的文件
        返回: (success_count, error_count, error_messages)
        """
        file_name = uploaded_file.name
        file_ext = file_name.rsplit('.', 1)[-1].lower()
        
        try:
            if file_ext == 'csv':
                df = pd.read_csv(uploaded_file, encoding='utf-8')
            elif file_ext in ['xlsx', 'xls']:
                df = pd.read_excel(uploaded_file)
            else:
                return 0, 0, ['不支持的文件格式，请上传CSV或Excel文件']
        except Exception as e:
            return 0, 0, [f'文件读取失败: {str(e)}']
        
        df = cls.clean_data(df)
        
        success_count = 0
        error_count = 0
        error_messages = []
        
        sales_records = []
        for idx, row in df.iterrows():
            try:
                record = cls.create_sales_record(row)
                if record:
                    sales_records.append(record)
                    success_count += 1
            except Exception as e:
                error_count += 1
                if len(error_messages) < 10:
                    error_messages.append(f'第{idx + 2}行: {str(e)}')
        
        if sales_records:
            SalesData.objects.bulk_create(sales_records, batch_size=500)
        
        DataUploadRecord.objects.create(
            file_name=file_name,
            file_path=f'media/uploads/{file_name}',
            total_rows=len(df),
            success_rows=success_count,
            error_rows=error_count,
            error_message='\n'.join(error_messages) if error_messages else ''
        )
        
        return success_count, error_count, error_messages
    
    @classmethod
    def clean_data(cls, df):
        """数据清洗"""
        df = df.rename(columns=cls.FIELD_MAPPING)
        
        required_fields = ['order_id', 'user_id', 'product_category', 'order_time', 'payment_amount']
        available_fields = [f for f in required_fields if f in df.columns]
        
        if len(available_fields) < len(required_fields):
            missing = set(required_fields) - set(available_fields)
            raise ValueError(f'缺少必要字段: {missing}')
        
        df = df.dropna(subset=required_fields)
        
        if 'quantity' not in df.columns:
            df['quantity'] = 1
        else:
            df['quantity'] = df['quantity'].fillna(1)
        
        if 'province' not in df.columns:
            df['province'] = '未知'
        else:
            df['province'] = df['province'].fillna('未知')
        
        if 'product_name' not in df.columns:
            df['product_name'] = ''
        else:
            df['product_name'] = df['product_name'].fillna('')
        
        if 'payment_method' not in df.columns:
            df['payment_method'] = 'alipay'
        else:
            df['payment_method'] = df['payment_method'].apply(
                lambda x: cls.PAYMENT_MAPPING.get(str(x).strip(), 'other')
            )
        
        df['payment_amount'] = pd.to_numeric(df['payment_amount'], errors='coerce')
        df['quantity'] = pd.to_numeric(df['quantity'], errors='coerce')
        df['order_time'] = pd.to_datetime(df['order_time'], errors='coerce')
        
        df = df.dropna(subset=['payment_amount', 'quantity', 'order_time'])
        
        df['payment_amount'] = df['payment_amount'].clip(lower=0)
        df['quantity'] = df['quantity'].clip(lower=1).astype(int)
        
        return df
    
    @classmethod
    def create_sales_record(cls, row):
        """创建销售数据记录"""
        return SalesData(
            order_id=str(row['order_id'])[:100],
            user_id=str(row['user_id'])[:100],
            product_category=str(row['product_category'])[:100],
            product_name=str(row.get('product_name', ''))[:200],
            order_time=row['order_time'],
            payment_amount=row['payment_amount'],
            quantity=int(row['quantity']),
            province=str(row['province'])[:50],
            payment_method=row['payment_method'],
        )


class DataAnalyzer:
    """数据分析类"""
    
    def __init__(self, queryset):
        self.queryset = queryset
        self.df = self._queryset_to_dataframe()
    
    def _queryset_to_dataframe(self):
        """将QuerySet转换为DataFrame"""
        values = self.queryset.values(
            'order_id', 'user_id', 'product_category', 'product_name',
            'order_time', 'payment_amount', 'quantity', 'province', 'payment_method'
        )
        df = pd.DataFrame(list(values))
        if not df.empty:
            df['order_time'] = pd.to_datetime(df['order_time'])
        return df
    
    def get_summary_stats(self):
        """获取总体统计"""
        if self.df.empty:
            return {
                'total_sales': 0,
                'total_orders': 0,
                'total_users': 0,
                'avg_order_value': 0,
                'total_quantity': 0,
            }
        
        return {
            'total_sales': float(self.df['payment_amount'].sum()),
            'total_orders': len(self.df),
            'total_users': self.df['user_id'].nunique(),
            'avg_order_value': float(self.df['payment_amount'].mean()),
            'total_quantity': int(self.df['quantity'].sum()),
        }
    
    def analyze_time_trend(self, freq='D'):
        """
        时间维度分析
        freq: D-日, W-周, M-月
        """
        if self.df.empty:
            return pd.DataFrame()
        
        df = self.df.copy()
        df['period'] = df['order_time'].dt.to_period(freq)
        
        trend = df.groupby('period').agg({
            'payment_amount': 'sum',
            'order_id': 'count',
            'quantity': 'sum'
        }).reset_index()
        
        trend.columns = ['period', 'sales', 'orders', 'quantity']
        trend['period'] = trend['period'].astype(str)
        
        return trend.to_dict('records')
    
    def analyze_hourly_distribution(self):
        """高峰时段分析"""
        if self.df.empty:
            return []
        
        df = self.df.copy()
        df['hour'] = df['order_time'].dt.hour
        
        hourly = df.groupby('hour').agg({
            'payment_amount': 'sum',
            'order_id': 'count'
        }).reset_index()
        
        hourly.columns = ['hour', 'sales', 'orders']
        
        return hourly.to_dict('records')
    
    def analyze_product_category(self):
        """商品类别分析"""
        if self.df.empty:
            return {'ranking': [], 'hot': [], 'cold': []}
        
        category_stats = self.df.groupby('product_category').agg({
            'payment_amount': 'sum',
            'quantity': 'sum',
            'order_id': 'count'
        }).reset_index()
        
        category_stats.columns = ['category', 'sales', 'quantity', 'orders']
        category_stats = category_stats.sort_values('sales', ascending=False)
        
        ranking = category_stats.to_dict('records')
        
        threshold_sales = category_stats['sales'].quantile(0.8)
        threshold_orders = category_stats['orders'].quantile(0.2)
        
        hot = category_stats[category_stats['sales'] >= threshold_sales].to_dict('records')
        cold = category_stats[category_stats['orders'] <= threshold_orders].to_dict('records')
        
        return {
            'ranking': ranking,
            'hot': hot[:5],
            'cold': cold[:5]
        }
    
    def analyze_province(self):
        """省份分布分析"""
        if self.df.empty:
            return []
        
        province_stats = self.df.groupby('province').agg({
            'payment_amount': 'sum',
            'order_id': 'count',
            'user_id': 'nunique'
        }).reset_index()
        
        province_stats.columns = ['province', 'sales', 'orders', 'users']
        province_stats = province_stats.sort_values('sales', ascending=False)
        
        return province_stats.to_dict('records')
    
    def analyze_payment_method(self):
        """支付方式分析"""
        if self.df.empty:
            return []
        
        payment_stats = self.df.groupby('payment_method').agg({
            'payment_amount': 'sum',
            'order_id': 'count'
        }).reset_index()
        
        payment_stats.columns = ['method', 'sales', 'orders']
        total_orders = payment_stats['orders'].sum()
        total_sales = payment_stats['sales'].sum()
        
        payment_stats['orders_pct'] = (payment_stats['orders'] / total_orders * 100).round(2)
        payment_stats['sales_pct'] = (payment_stats['sales'] / total_sales * 100).round(2)
        
        method_names = {
            'alipay': '支付宝',
            'wechat': '微信支付',
            'bank': '银行卡',
            'cash': '货到付款',
            'other': '其他'
        }
        payment_stats['method_name'] = payment_stats['method'].map(method_names)
        
        return payment_stats.to_dict('records')
    
    def analyze_user_behavior(self):
        """用户行为分析"""
        if self.df.empty:
            return {'repurchase_rate': 0, 'user_value': []}
        
        user_stats = self.df.groupby('user_id').agg({
            'payment_amount': 'sum',
            'order_id': 'count'
        }).reset_index()
        
        user_stats.columns = ['user_id', 'total_spent', 'order_count']
        
        total_users = len(user_stats)
        repeat_users = len(user_stats[user_stats['order_count'] > 1])
        repurchase_rate = (repeat_users / total_users * 100) if total_users > 0 else 0
        
        user_value = user_stats.sort_values('total_spent', ascending=False).head(10)
        user_value['avg_order'] = (user_value['total_spent'] / user_value['order_count']).round(2)
        
        return {
            'repurchase_rate': round(repurchase_rate, 2),
            'total_users': total_users,
            'repeat_users': repeat_users,
            'user_value': user_value.to_dict('records')
        }
    
    def get_daily_sales_trend(self, days=30):
        """获取最近N天的销售趋势"""
        if self.df.empty:
            return []
        
        end_date = self.df['order_time'].max()
        start_date = end_date - timedelta(days=days)
        
        df_filtered = self.df[self.df['order_time'] >= start_date]
        
        daily = df_filtered.groupby(df_filtered['order_time'].dt.date).agg({
            'payment_amount': 'sum',
            'order_id': 'count'
        }).reset_index()
        
        daily.columns = ['date', 'sales', 'orders']
        
        return daily.to_dict('records')
