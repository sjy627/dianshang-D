"""
示例数据生成脚本
运行此脚本生成测试数据
"""
import os
import sys
import django
import random
from datetime import datetime, timedelta

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecommerce_analysis.settings')
django.setup()

from sales.models import SalesData

PRODUCT_CATEGORIES = [
    '电子产品', '服装鞋帽', '食品饮料', '家居用品', '美妆护肤',
    '运动户外', '图书音像', '母婴用品', '数码配件', '家用电器'
]

PRODUCT_NAMES = {
    '电子产品': ['智能手机', '平板电脑', '笔记本电脑', '智能手表', '耳机'],
    '服装鞋帽': ['T恤', '牛仔裤', '运动鞋', '羽绒服', '连衣裙'],
    '食品饮料': ['零食礼盒', '进口水果', '茶叶', '咖啡', '牛奶'],
    '家居用品': ['床上四件套', '收纳箱', '台灯', '抱枕', '地毯'],
    '美妆护肤': ['面膜', '精华液', '口红', '防晒霜', '洁面乳'],
    '运动户外': ['瑜伽垫', '跑步机', '登山包', '帐篷', '运动水壶'],
    '图书音像': ['畅销小说', '编程书籍', '音乐CD', '电影DVD', '杂志'],
    '母婴用品': ['奶粉', '纸尿裤', '婴儿推车', '玩具', '童装'],
    '数码配件': ['手机壳', '充电宝', '数据线', '存储卡', '键盘'],
    '家用电器': ['电饭煲', '吸尘器', '空气净化器', '电风扇', '加湿器']
}

PROVINCES = [
    '广东', '江苏', '浙江', '山东', '河南', '四川', '湖北', '湖南',
    '河北', '福建', '安徽', '北京', '上海', '陕西', '辽宁', '江西',
    '重庆', '广西', '云南', '天津', '山西', '贵州', '黑龙江', '吉林'
]

PAYMENT_METHODS = ['alipay', 'wechat', 'bank', 'cash', 'other']


def generate_sample_data(num_records=1000):
    """生成示例数据"""
    print(f'开始生成 {num_records} 条示例数据...')
    
    records = []
    base_date = datetime.now() - timedelta(days=90)
    
    for i in range(num_records):
        order_time = base_date + timedelta(
            days=random.randint(0, 90),
            hours=random.randint(0, 23),
            minutes=random.randint(0, 59)
        )
        
        category = random.choice(PRODUCT_CATEGORIES)
        product_name = random.choice(PRODUCT_NAMES.get(category, ['通用商品']))
        
        base_price = random.randint(10, 5000)
        quantity = random.choices([1, 2, 3, 4, 5], weights=[50, 25, 15, 7, 3])[0]
        
        record = SalesData(
            order_id=f'ORD{datetime.now().strftime("%Y%m%d")}{random.randint(100000, 999999)}',
            user_id=f'U{random.randint(10000, 99999)}',
            product_category=category,
            product_name=product_name,
            order_time=order_time,
            payment_amount=base_price * quantity,
            quantity=quantity,
            province=random.choice(PROVINCES),
            payment_method=random.choice(PAYMENT_METHODS),
            is_returned=random.random() < 0.02
        )
        records.append(record)
        
        if len(records) >= 500:
            SalesData.objects.bulk_create(records)
            records = []
            print(f'已生成 {i + 1} 条数据...')
    
    if records:
        SalesData.objects.bulk_create(records)
    
    print(f'成功生成 {num_records} 条示例数据！')


def clear_data():
    """清除所有数据"""
    print('正在清除数据...')
    SalesData.objects.all().delete()
    print('数据已清除')


if __name__ == '__main__':
    if len(sys.argv) > 1:
        if sys.argv[1] == 'clear':
            clear_data()
        elif sys.argv[1].isdigit():
            generate_sample_data(int(sys.argv[1]))
        else:
            print('用法: python generate_sample_data.py [数量|clear]')
            print('  数量: 生成指定数量的示例数据（默认1000）')
            print('  clear: 清除所有数据')
    else:
        generate_sample_data()
