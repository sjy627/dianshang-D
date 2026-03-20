"""
销售数据分析视图
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse, HttpResponse
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Sum, Count, Avg
from django.utils import timezone
from datetime import datetime, timedelta
import json
import os

from .models import SalesData, DataUploadRecord, AnalysisReport
from .forms import SalesDataFilterForm, SalesDataForm, DataUploadForm
from .utils import DataProcessor, DataAnalyzer
from .charts import ChartGenerator
from .report_generator import ReportGenerator


def index(request):
    """首页"""
    total_sales = SalesData.objects.aggregate(total=Sum('payment_amount'))['total'] or 0
    total_orders = SalesData.objects.count()
    total_users = SalesData.objects.values('user_id').distinct().count()
    avg_order = SalesData.objects.aggregate(avg=Avg('payment_amount'))['avg'] or 0
    
    recent_uploads = DataUploadRecord.objects.all()[:5]
    recent_reports = AnalysisReport.objects.all()[:5]
    
    context = {
        'total_sales': total_sales,
        'total_orders': total_orders,
        'total_users': total_users,
        'avg_order': avg_order,
        'recent_uploads': recent_uploads,
        'recent_reports': recent_reports,
    }
    return render(request, 'sales/index.html', context)


def data_upload(request):
    """数据上传"""
    if request.method == 'POST':
        form = DataUploadForm(request.POST, request.FILES)
        if form.is_valid():
            uploaded_file = request.FILES['file']
            success_count, error_count, error_messages = DataProcessor.process_uploaded_file(uploaded_file)
            
            if success_count > 0:
                messages.success(request, f'成功导入 {success_count} 条数据')
            if error_count > 0:
                messages.warning(request, f'有 {error_count} 条数据导入失败')
                for msg in error_messages[:5]:
                    messages.error(request, msg)
            
            return redirect('sales:data_list')
    else:
        form = DataUploadForm()
    
    upload_records = DataUploadRecord.objects.all()[:10]
    
    return render(request, 'sales/data_upload.html', {
        'form': form,
        'upload_records': upload_records
    })


def data_list(request):
    """数据列表"""
    queryset = SalesData.objects.all()
    
    filter_form = SalesDataFilterForm(request.GET)
    if filter_form.is_valid():
        start_date = filter_form.cleaned_data.get('start_date')
        end_date = filter_form.cleaned_data.get('end_date')
        product_category = filter_form.cleaned_data.get('product_category')
        province = filter_form.cleaned_data.get('province')
        payment_method = filter_form.cleaned_data.get('payment_method')
        min_amount = filter_form.cleaned_data.get('min_amount')
        max_amount = filter_form.cleaned_data.get('max_amount')
        
        if start_date:
            queryset = queryset.filter(order_time__date__gte=start_date)
        if end_date:
            queryset = queryset.filter(order_time__date__lte=end_date)
        if product_category:
            queryset = queryset.filter(product_category__icontains=product_category)
        if province:
            queryset = queryset.filter(province__icontains=province)
        if payment_method:
            queryset = queryset.filter(payment_method=payment_method)
        if min_amount:
            queryset = queryset.filter(payment_amount__gte=min_amount)
        if max_amount:
            queryset = queryset.filter(payment_amount__lte=max_amount)
    
    paginator = Paginator(queryset, 50)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'sales/data_list.html', {
        'page_obj': page_obj,
        'filter_form': filter_form,
        'total_count': queryset.count()
    })


def data_detail(request, pk):
    """数据详情"""
    sales_data = get_object_or_404(SalesData, pk=pk)
    return render(request, 'sales/data_detail.html', {'sales_data': sales_data})


def data_edit(request, pk):
    """数据编辑"""
    sales_data = get_object_or_404(SalesData, pk=pk)
    
    if request.method == 'POST':
        form = SalesDataForm(request.POST, instance=sales_data)
        if form.is_valid():
            form.save()
            messages.success(request, '数据更新成功')
            return redirect('sales:data_list')
    else:
        form = SalesDataForm(instance=sales_data)
    
    return render(request, 'sales/data_form.html', {
        'form': form,
        'sales_data': sales_data,
        'title': '编辑销售数据'
    })


def data_delete(request, pk):
    """数据删除"""
    sales_data = get_object_or_404(SalesData, pk=pk)
    
    if request.method == 'POST':
        sales_data.delete()
        messages.success(request, '数据删除成功')
        return redirect('sales:data_list')
    
    return render(request, 'sales/data_confirm_delete.html', {'sales_data': sales_data})


def data_batch_delete(request):
    """批量删除"""
    if request.method == 'POST':
        ids = request.POST.getlist('selected_ids')
        if ids:
            SalesData.objects.filter(id__in=ids).delete()
            messages.success(request, f'成功删除 {len(ids)} 条数据')
        return redirect('sales:data_list')
    
    return redirect('sales:data_list')


def analysis_dashboard(request):
    """分析仪表盘"""
    queryset = SalesData.objects.all()
    
    filter_form = SalesDataFilterForm(request.GET)
    if filter_form.is_valid():
        start_date = filter_form.cleaned_data.get('start_date')
        end_date = filter_form.cleaned_data.get('end_date')
        product_category = filter_form.cleaned_data.get('product_category')
        province = filter_form.cleaned_data.get('province')
        
        if start_date:
            queryset = queryset.filter(order_time__date__gte=start_date)
        if end_date:
            queryset = queryset.filter(order_time__date__lte=end_date)
        if product_category:
            queryset = queryset.filter(product_category__icontains=product_category)
        if province:
            queryset = queryset.filter(province__icontains=province)
    
    analyzer = DataAnalyzer(queryset)
    
    summary = analyzer.get_summary_stats()
    time_trend = analyzer.analyze_time_trend('D')[:30]
    category_analysis = analyzer.analyze_product_category()
    province_analysis = analyzer.analyze_province()
    payment_analysis = analyzer.analyze_payment_method()
    user_analysis = analyzer.analyze_user_behavior()
    hourly_analysis = analyzer.analyze_hourly_distribution()
    
    chart_gen = ChartGenerator()
    
    trend_chart_b64, trend_chart_plotly = chart_gen.generate_sales_trend_chart(time_trend)
    category_chart_b64, category_chart_plotly = chart_gen.generate_category_bar_chart(
        category_analysis.get('ranking', [])
    )
    payment_chart_b64, payment_chart_plotly = chart_gen.generate_payment_pie_chart(payment_analysis)
    province_chart_b64, province_chart_plotly = chart_gen.generate_province_heatmap(province_analysis)
    hourly_chart_b64, hourly_chart_plotly = chart_gen.generate_hourly_chart(hourly_analysis)
    
    context = {
        'filter_form': filter_form,
        'summary': summary,
        'time_trend': time_trend,
        'category_analysis': category_analysis,
        'province_analysis': province_analysis,
        'payment_analysis': payment_analysis,
        'user_analysis': user_analysis,
        'hourly_analysis': hourly_analysis,
        'trend_chart': trend_chart_b64,
        'category_chart': category_chart_b64,
        'payment_chart': payment_chart_b64,
        'province_chart': province_chart_b64,
        'hourly_chart': hourly_chart_b64,
        'trend_chart_plotly': trend_chart_plotly.to_html(include_plotlyjs=False, full_html=False) if trend_chart_plotly else '',
        'category_chart_plotly': category_chart_plotly.to_html(include_plotlyjs=False, full_html=False) if category_chart_plotly else '',
        'payment_chart_plotly': payment_chart_plotly.to_html(include_plotlyjs=False, full_html=False) if payment_chart_plotly else '',
        'province_chart_plotly': province_chart_plotly.to_html(include_plotlyjs=False, full_html=False) if province_chart_plotly else '',
        'hourly_chart_plotly': hourly_chart_plotly.to_html(include_plotlyjs=False, full_html=False) if hourly_chart_plotly else '',
    }
    
    return render(request, 'sales/analysis_dashboard.html', context)


def time_analysis(request):
    """时间维度分析"""
    queryset = SalesData.objects.all()
    
    freq = request.GET.get('freq', 'D')
    
    filter_form = SalesDataFilterForm(request.GET)
    if filter_form.is_valid():
        start_date = filter_form.cleaned_data.get('start_date')
        end_date = filter_form.cleaned_data.get('end_date')
        
        if start_date:
            queryset = queryset.filter(order_time__date__gte=start_date)
        if end_date:
            queryset = queryset.filter(order_time__date__lte=end_date)
    
    analyzer = DataAnalyzer(queryset)
    
    time_trend = analyzer.analyze_time_trend(freq)
    hourly_analysis = analyzer.analyze_hourly_distribution()
    daily_trend = analyzer.get_daily_sales_trend(30)
    
    chart_gen = ChartGenerator()
    trend_chart_b64, _ = chart_gen.generate_sales_trend_chart(time_trend, f'销售趋势图 ({"日" if freq=="D" else "周" if freq=="W" else "月"})')
    hourly_chart_b64, _ = chart_gen.generate_hourly_chart(hourly_analysis)
    
    context = {
        'filter_form': filter_form,
        'freq': freq,
        'time_trend': time_trend,
        'hourly_analysis': hourly_analysis,
        'daily_trend': daily_trend,
        'trend_chart': trend_chart_b64,
        'hourly_chart': hourly_chart_b64,
    }
    
    return render(request, 'sales/time_analysis.html', context)


def product_analysis(request):
    """商品维度分析"""
    queryset = SalesData.objects.all()
    
    filter_form = SalesDataFilterForm(request.GET)
    if filter_form.is_valid():
        start_date = filter_form.cleaned_data.get('start_date')
        end_date = filter_form.cleaned_data.get('end_date')
        product_category = filter_form.cleaned_data.get('product_category')
        
        if start_date:
            queryset = queryset.filter(order_time__date__gte=start_date)
        if end_date:
            queryset = queryset.filter(order_time__date__lte=end_date)
        if product_category:
            queryset = queryset.filter(product_category__icontains=product_category)
    
    analyzer = DataAnalyzer(queryset)
    
    category_analysis = analyzer.analyze_product_category()
    
    chart_gen = ChartGenerator()
    category_chart_b64, _ = chart_gen.generate_category_bar_chart(
        category_analysis.get('ranking', [])
    )
    
    context = {
        'filter_form': filter_form,
        'category_analysis': category_analysis,
        'category_chart': category_chart_b64,
    }
    
    return render(request, 'sales/product_analysis.html', context)


def user_analysis(request):
    """用户维度分析"""
    queryset = SalesData.objects.all()
    
    filter_form = SalesDataFilterForm(request.GET)
    if filter_form.is_valid():
        start_date = filter_form.cleaned_data.get('start_date')
        end_date = filter_form.cleaned_data.get('end_date')
        province = filter_form.cleaned_data.get('province')
        
        if start_date:
            queryset = queryset.filter(order_time__date__gte=start_date)
        if end_date:
            queryset = queryset.filter(order_time__date__lte=end_date)
        if province:
            queryset = queryset.filter(province__icontains=province)
    
    analyzer = DataAnalyzer(queryset)
    
    province_analysis = analyzer.analyze_province()
    user_behavior = analyzer.analyze_user_behavior()
    
    chart_gen = ChartGenerator()
    province_chart_b64, _ = chart_gen.generate_province_heatmap(province_analysis)
    user_chart_b64, _ = chart_gen.generate_user_value_chart(user_behavior.get('user_value', []))
    
    context = {
        'filter_form': filter_form,
        'province_analysis': province_analysis,
        'user_behavior': user_behavior,
        'province_chart': province_chart_b64,
        'user_chart': user_chart_b64,
    }
    
    return render(request, 'sales/user_analysis.html', context)


def transaction_analysis(request):
    """交易维度分析"""
    queryset = SalesData.objects.all()
    
    filter_form = SalesDataFilterForm(request.GET)
    if filter_form.is_valid():
        start_date = filter_form.cleaned_data.get('start_date')
        end_date = filter_form.cleaned_data.get('end_date')
        payment_method = filter_form.cleaned_data.get('payment_method')
        
        if start_date:
            queryset = queryset.filter(order_time__date__gte=start_date)
        if end_date:
            queryset = queryset.filter(order_time__date__lte=end_date)
        if payment_method:
            queryset = queryset.filter(payment_method=payment_method)
    
    analyzer = DataAnalyzer(queryset)
    
    payment_analysis = analyzer.analyze_payment_method()
    user_behavior = analyzer.analyze_user_behavior()
    summary = analyzer.get_summary_stats()
    
    chart_gen = ChartGenerator()
    payment_chart_b64, _ = chart_gen.generate_payment_pie_chart(payment_analysis)
    
    context = {
        'filter_form': filter_form,
        'payment_analysis': payment_analysis,
        'user_behavior': user_behavior,
        'summary': summary,
        'payment_chart': payment_chart_b64,
    }
    
    return render(request, 'sales/transaction_analysis.html', context)


def generate_report(request):
    """生成分析报告"""
    if request.method == 'POST':
        start_date_str = request.POST.get('start_date')
        end_date_str = request.POST.get('end_date')
        title = request.POST.get('title', '电商销售数据分析报告')
        
        try:
            start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
            end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
        except (ValueError, TypeError):
            start_date = timezone.now().date() - timedelta(days=30)
            end_date = timezone.now().date()
        
        queryset = SalesData.objects.filter(
            order_time__date__gte=start_date,
            order_time__date__lte=end_date
        )
        
        analyzer = DataAnalyzer(queryset)
        
        analysis_results = {
            'summary': analyzer.get_summary_stats(),
            'time_trend': analyzer.analyze_time_trend('D'),
            'category_analysis': analyzer.analyze_product_category(),
            'province_analysis': analyzer.analyze_province(),
            'payment_analysis': analyzer.analyze_payment_method(),
            'user_analysis': analyzer.analyze_user_behavior(),
            'hourly_analysis': analyzer.analyze_hourly_distribution(),
        }
        
        report_gen = ReportGenerator()
        
        text_report = report_gen.generate_text_report(analysis_results)
        
        pdf_path, pdf_filename = report_gen.generate_pdf_report(analysis_results, title)
        
        report = report_gen.save_report_to_db(
            title=title,
            content=text_report,
            start_date=start_date,
            end_date=end_date,
            summary=analysis_results['summary'],
            pdf_path=f'reports/{pdf_filename}'
        )
        
        messages.success(request, '报告生成成功')
        return redirect('sales:report_list')
    
    return render(request, 'sales/generate_report.html')


def report_list(request):
    """报告列表"""
    reports = AnalysisReport.objects.all()
    
    paginator = Paginator(reports, 20)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'sales/report_list.html', {'page_obj': page_obj})


def report_detail(request, pk):
    """报告详情"""
    report = get_object_or_404(AnalysisReport, pk=pk)
    return render(request, 'sales/report_detail.html', {'report': report})


def report_download(request, pk):
    """下载报告PDF"""
    report = get_object_or_404(AnalysisReport, pk=pk)
    
    if report.pdf_file:
        response = HttpResponse(report.pdf_file, content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="{report.title}.pdf"'
        return response
    else:
        messages.error(request, 'PDF文件不存在')
        return redirect('sales:report_detail', pk=pk)


def chart_download(request):
    """下载图表"""
    chart_type = request.GET.get('type', 'trend')
    
    queryset = SalesData.objects.all()
    analyzer = DataAnalyzer(queryset)
    chart_gen = ChartGenerator()
    
    charts = {
        'trend': lambda: chart_gen.generate_sales_trend_chart(analyzer.analyze_time_trend('D')),
        'category': lambda: chart_gen.generate_category_bar_chart(analyzer.analyze_product_category().get('ranking', [])),
        'payment': lambda: chart_gen.generate_payment_pie_chart(analyzer.analyze_payment_method()),
        'province': lambda: chart_gen.generate_province_heatmap(analyzer.analyze_province()),
        'hourly': lambda: chart_gen.generate_hourly_chart(analyzer.analyze_hourly_distribution()),
    }
    
    if chart_type in charts:
        _, plotly_fig = charts[chart_type]()
        if plotly_fig:
            html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
</head>
<body>
    {plotly_fig.to_html(include_plotlyjs=False, full_html=False)}
</body>
</html>
            """
            response = HttpResponse(html_content, content_type='text/html')
            response['Content-Disposition'] = f'attachment; filename="{chart_type}_chart.html"'
            return response
    
    return HttpResponse('Invalid chart type', status=400)


def api_summary(request):
    """API: 获取汇总数据"""
    queryset = SalesData.objects.all()
    analyzer = DataAnalyzer(queryset)
    summary = analyzer.get_summary_stats()
    return JsonResponse(summary)


def api_time_trend(request):
    """API: 获取时间趋势数据"""
    queryset = SalesData.objects.all()
    freq = request.GET.get('freq', 'D')
    
    analyzer = DataAnalyzer(queryset)
    trend = analyzer.analyze_time_trend(freq)
    
    return JsonResponse({'data': trend})


def api_category_analysis(request):
    """API: 获取商品类别分析数据"""
    queryset = SalesData.objects.all()
    analyzer = DataAnalyzer(queryset)
    analysis = analyzer.analyze_product_category()
    
    return JsonResponse(analysis)


def api_province_analysis(request):
    """API: 获取省份分析数据"""
    queryset = SalesData.objects.all()
    analyzer = DataAnalyzer(queryset)
    analysis = analyzer.analyze_province()
    
    return JsonResponse({'data': analysis})


def api_payment_analysis(request):
    """API: 获取支付方式分析数据"""
    queryset = SalesData.objects.all()
    analyzer = DataAnalyzer(queryset)
    analysis = analyzer.analyze_payment_method()
    
    return JsonResponse({'data': analysis})
