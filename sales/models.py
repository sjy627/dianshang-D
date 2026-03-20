from django.db import models
from django.core.validators import MinValueValidator


class SalesData(models.Model):
    PAYMENT_CHOICES = [
        ('alipay', '支付宝'),
        ('wechat', '微信支付'),
        ('bank', '银行卡'),
        ('cash', '货到付款'),
        ('other', '其他'),
    ]

    order_id = models.CharField('订单号', max_length=100, db_index=True)
    user_id = models.CharField('用户ID', max_length=100, db_index=True)
    product_category = models.CharField('商品类别', max_length=100, db_index=True)
    product_name = models.CharField('商品名称', max_length=200, blank=True, default='')
    order_time = models.DateTimeField('下单时间', db_index=True)
    payment_amount = models.DecimalField('支付金额', max_digits=12, decimal_places=2, validators=[MinValueValidator(0)])
    quantity = models.IntegerField('销量', validators=[MinValueValidator(1)], default=1)
    province = models.CharField('省份', max_length=50, db_index=True)
    payment_method = models.CharField('支付方式', max_length=20, choices=PAYMENT_CHOICES, default='alipay')
    is_returned = models.BooleanField('是否退货', default=False)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        verbose_name = '销售数据'
        verbose_name_plural = '销售数据'
        ordering = ['-order_time']
        indexes = [
            models.Index(fields=['order_time', 'product_category']),
            models.Index(fields=['province', 'order_time']),
        ]

    def __str__(self):
        return f'{self.order_id} - {self.product_category}'


class DataUploadRecord(models.Model):
    file_name = models.CharField('文件名', max_length=255)
    file_path = models.CharField('文件路径', max_length=500)
    total_rows = models.IntegerField('总行数', default=0)
    success_rows = models.IntegerField('成功导入行数', default=0)
    error_rows = models.IntegerField('错误行数', default=0)
    error_message = models.TextField('错误信息', blank=True, default='')
    uploaded_at = models.DateTimeField('上传时间', auto_now_add=True)
    uploaded_by = models.CharField('上传者', max_length=100, blank=True, default='admin')

    class Meta:
        verbose_name = '数据上传记录'
        verbose_name_plural = '数据上传记录'
        ordering = ['-uploaded_at']

    def __str__(self):
        return f'{self.file_name} - {self.uploaded_at.strftime("%Y-%m-%d %H:%M")}'


class AnalysisReport(models.Model):
    title = models.CharField('报告标题', max_length=200)
    content = models.TextField('报告内容')
    start_date = models.DateField('分析开始日期')
    end_date = models.DateField('分析结束日期')
    total_sales = models.DecimalField('总销售额', max_digits=14, decimal_places=2, default=0)
    total_orders = models.IntegerField('总订单数', default=0)
    total_users = models.IntegerField('总用户数', default=0)
    avg_order_value = models.DecimalField('平均客单价', max_digits=10, decimal_places=2, default=0)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    pdf_file = models.FileField('PDF文件', upload_to='reports/', blank=True, null=True)

    class Meta:
        verbose_name = '分析报告'
        verbose_name_plural = '分析报告'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.title} - {self.created_at.strftime("%Y-%m-%d")}'
