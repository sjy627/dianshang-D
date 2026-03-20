"""
销售数据分析URL配置
"""
from django.urls import path
from . import views

app_name = 'sales'

urlpatterns = [
    path('', views.index, name='index'),
    
    path('upload/', views.data_upload, name='data_upload'),
    path('data/', views.data_list, name='data_list'),
    path('data/<int:pk>/', views.data_detail, name='data_detail'),
    path('data/<int:pk>/edit/', views.data_edit, name='data_edit'),
    path('data/<int:pk>/delete/', views.data_delete, name='data_delete'),
    path('data/batch-delete/', views.data_batch_delete, name='data_batch_delete'),
    
    path('analysis/', views.analysis_dashboard, name='analysis_dashboard'),
    path('analysis/time/', views.time_analysis, name='time_analysis'),
    path('analysis/product/', views.product_analysis, name='product_analysis'),
    path('analysis/user/', views.user_analysis, name='user_analysis'),
    path('analysis/transaction/', views.transaction_analysis, name='transaction_analysis'),
    
    path('report/generate/', views.generate_report, name='generate_report'),
    path('report/', views.report_list, name='report_list'),
    path('report/<int:pk>/', views.report_detail, name='report_detail'),
    path('report/<int:pk>/download/', views.report_download, name='report_download'),
    
    path('chart/download/', views.chart_download, name='chart_download'),
    
    path('api/summary/', views.api_summary, name='api_summary'),
    path('api/time-trend/', views.api_time_trend, name='api_time_trend'),
    path('api/category/', views.api_category_analysis, name='api_category_analysis'),
    path('api/province/', views.api_province_analysis, name='api_province_analysis'),
    path('api/payment/', views.api_payment_analysis, name='api_payment_analysis'),
]
