from django.contrib import admin
from .models import SalesData, DataUploadRecord, AnalysisReport


@admin.register(SalesData)
class SalesDataAdmin(admin.ModelAdmin):
    list_display = ['order_id', 'user_id', 'product_category', 'order_time', 'payment_amount', 'quantity', 'province', 'payment_method']
    list_filter = ['product_category', 'province', 'payment_method', 'order_time', 'is_returned']
    search_fields = ['order_id', 'user_id', 'product_name']
    date_hierarchy = 'order_time'
    ordering = ['-order_time']
    list_per_page = 50


@admin.register(DataUploadRecord)
class DataUploadRecordAdmin(admin.ModelAdmin):
    list_display = ['file_name', 'total_rows', 'success_rows', 'error_rows', 'uploaded_at']
    list_filter = ['uploaded_at']
    readonly_fields = ['uploaded_at']
    ordering = ['-uploaded_at']


@admin.register(AnalysisReport)
class AnalysisReportAdmin(admin.ModelAdmin):
    list_display = ['title', 'start_date', 'end_date', 'total_sales', 'total_orders', 'created_at']
    list_filter = ['created_at', 'start_date', 'end_date']
    search_fields = ['title']
    readonly_fields = ['created_at']
    ordering = ['-created_at']
