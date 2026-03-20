"""
分析报告生成模块
生成文字版销售分析报告并导出PDF
"""
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from datetime import datetime
import os
from django.conf import settings
from .models import AnalysisReport


class ReportGenerator:
    """报告生成器"""
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._setup_styles()
    
    def _setup_styles(self):
        """设置样式"""
        self.styles.add(ParagraphStyle(
            name='ChineseTitle',
            fontSize=18,
            leading=24,
            alignment=TA_CENTER,
            spaceAfter=20,
            fontName='Helvetica-Bold'
        ))
        
        self.styles.add(ParagraphStyle(
            name='ChineseHeading',
            fontSize=14,
            leading=18,
            spaceBefore=15,
            spaceAfter=10,
            fontName='Helvetica-Bold'
        ))
        
        self.styles.add(ParagraphStyle(
            name='ChineseBody',
            fontSize=10,
            leading=14,
            alignment=TA_JUSTIFY,
            spaceAfter=8,
            fontName='Helvetica'
        ))
    
    def generate_text_report(self, analysis_results):
        """
        生成文字版分析报告
        analysis_results: 包含各维度分析结果的字典
        """
        summary = analysis_results.get('summary', {})
        time_trend = analysis_results.get('time_trend', [])
        category_analysis = analysis_results.get('category_analysis', {})
        province_analysis = analysis_results.get('province_analysis', [])
        payment_analysis = analysis_results.get('payment_analysis', [])
        user_analysis = analysis_results.get('user_analysis', {})
        hourly_analysis = analysis_results.get('hourly_analysis', [])
        
        report_lines = []
        
        report_lines.append("=" * 60)
        report_lines.append("电商销售数据分析报告")
        report_lines.append(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report_lines.append("=" * 60)
        report_lines.append("")
        
        report_lines.append("一、总体概况")
        report_lines.append("-" * 40)
        report_lines.append(f"总销售额: ¥{summary.get('total_sales', 0):,.2f}")
        report_lines.append(f"总订单数: {summary.get('total_orders', 0):,}")
        report_lines.append(f"总用户数: {summary.get('total_users', 0):,}")
        report_lines.append(f"平均客单价: ¥{summary.get('avg_order_value', 0):,.2f}")
        report_lines.append(f"总销量: {summary.get('total_quantity', 0):,}")
        report_lines.append("")
        
        report_lines.append("二、时间维度分析")
        report_lines.append("-" * 40)
        if time_trend:
            recent_trend = time_trend[-7:] if len(time_trend) > 7 else time_trend
            avg_sales = sum(t['sales'] for t in recent_trend) / len(recent_trend)
            report_lines.append(f"近期日均销售额: ¥{avg_sales:,.2f}")
            
            if len(time_trend) >= 2:
                latest = time_trend[-1]['sales']
                previous = time_trend[-2]['sales']
                change = ((latest - previous) / previous * 100) if previous > 0 else 0
                trend_desc = "上升" if change > 0 else "下降"
                report_lines.append(f"环比变化: {trend_desc} {abs(change):.1f}%")
        else:
            report_lines.append("暂无时间趋势数据")
        report_lines.append("")
        
        report_lines.append("三、商品维度分析")
        report_lines.append("-" * 40)
        ranking = category_analysis.get('ranking', [])
        if ranking:
            report_lines.append("销售排行TOP5:")
            for i, item in enumerate(ranking[:5], 1):
                report_lines.append(f"  {i}. {item['category']}: ¥{item['sales']:,.2f} ({item['orders']}单)")
            
            hot = category_analysis.get('hot', [])
            cold = category_analysis.get('cold', [])
            
            if hot:
                report_lines.append("\n热销商品类别:")
                for item in hot[:3]:
                    report_lines.append(f"  - {item['category']}: 销售额¥{item['sales']:,.2f}")
            
            if cold:
                report_lines.append("\n滞销商品类别:")
                for item in cold[:3]:
                    report_lines.append(f"  - {item['category']}: 仅{item['orders']}单")
        else:
            report_lines.append("暂无商品类别数据")
        report_lines.append("")
        
        report_lines.append("四、地域维度分析")
        report_lines.append("-" * 40)
        if province_analysis:
            report_lines.append("销售TOP5省份:")
            for i, item in enumerate(province_analysis[:5], 1):
                pct = (item['sales'] / summary.get('total_sales', 1) * 100)
                report_lines.append(f"  {i}. {item['province']}: ¥{item['sales']:,.2f} ({pct:.1f}%)")
        else:
            report_lines.append("暂无地域分布数据")
        report_lines.append("")
        
        report_lines.append("五、交易维度分析")
        report_lines.append("-" * 40)
        if payment_analysis:
            report_lines.append("支付方式分布:")
            for item in payment_analysis:
                report_lines.append(f"  - {item['method_name']}: {item['orders_pct']:.1f}%订单, {item['sales_pct']:.1f}%销售额")
        
        repurchase_rate = user_analysis.get('repurchase_rate', 0)
        report_lines.append(f"\n用户复购率: {repurchase_rate:.1f}%")
        report_lines.append(f"重复购买用户数: {user_analysis.get('repeat_users', 0)}")
        report_lines.append("")
        
        report_lines.append("六、高峰时段分析")
        report_lines.append("-" * 40)
        if hourly_analysis:
            sorted_hours = sorted(hourly_analysis, key=lambda x: x['orders'], reverse=True)
            report_lines.append("订单高峰时段TOP3:")
            for item in sorted_hours[:3]:
                report_lines.append(f"  - {item['hour']}:00 - {item['hour']+1}:00: {item['orders']}单")
        else:
            report_lines.append("暂无时段分布数据")
        report_lines.append("")
        
        report_lines.append("七、运营建议")
        report_lines.append("-" * 40)
        suggestions = self._generate_suggestions(analysis_results)
        for i, suggestion in enumerate(suggestions, 1):
            report_lines.append(f"{i}. {suggestion}")
        report_lines.append("")
        
        report_lines.append("=" * 60)
        report_lines.append("报告结束")
        report_lines.append("=" * 60)
        
        return "\n".join(report_lines)
    
    def _generate_suggestions(self, analysis_results):
        """生成运营建议"""
        suggestions = []
        
        summary = analysis_results.get('summary', {})
        category_analysis = analysis_results.get('category_analysis', {})
        user_analysis = analysis_results.get('user_analysis', {})
        hourly_analysis = analysis_results.get('hourly_analysis', [])
        province_analysis = analysis_results.get('province_analysis', [])
        
        avg_order = summary.get('avg_order_value', 0)
        if avg_order < 100:
            suggestions.append("平均客单价偏低，建议通过满减优惠、组合销售等方式提升客单价")
        elif avg_order > 500:
            suggestions.append("客单价表现良好，可继续优化高价值商品推荐")
        
        repurchase_rate = user_analysis.get('repurchase_rate', 0)
        if repurchase_rate < 20:
            suggestions.append("复购率较低，建议加强会员体系建设，推出积分兑换、会员专享优惠等活动")
        elif repurchase_rate > 40:
            suggestions.append("复购率表现优秀，用户忠诚度高，可考虑推出会员升级计划")
        
        hot = category_analysis.get('hot', [])
        cold = category_analysis.get('cold', [])
        if hot:
            suggestions.append(f"热销商品'{hot[0]['category']}'表现突出，建议增加库存并考虑关联商品搭配销售")
        if cold:
            suggestions.append(f"滞销商品'{cold[0]['category']}'销量较低，建议分析原因并考虑促销清仓或下架")
        
        if hourly_analysis:
            sorted_hours = sorted(hourly_analysis, key=lambda x: x['orders'], reverse=True)
            peak_hour = sorted_hours[0]['hour']
            suggestions.append(f"订单高峰集中在{peak_hour}:00-{peak_hour+1}:00，建议在该时段加强客服支持和营销活动")
        
        if province_analysis:
            top_province = province_analysis[0]['province']
            low_provinces = [p['province'] for p in province_analysis[-3:] if p['sales'] < summary.get('total_sales', 0) * 0.05]
            suggestions.append(f"'{top_province}'销售表现最佳，可作为重点运营区域")
            if low_provinces:
                suggestions.append(f"'{', '.join(low_provinces)}'等地区销售较低，建议分析原因并制定针对性推广策略")
        
        if not suggestions:
            suggestions.append("数据量较少，建议积累更多数据后进行深入分析")
        
        return suggestions
    
    def generate_pdf_report(self, analysis_results, title="电商销售数据分析报告", charts=None):
        """
        生成PDF报告
        charts: 图表文件路径列表
        """
        filename = f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        filepath = os.path.join(settings.MEDIA_ROOT, 'reports', filename)
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        doc = SimpleDocTemplate(filepath, pagesize=A4,
                               rightMargin=1.5*cm, leftMargin=1.5*cm,
                               topMargin=2*cm, bottomMargin=2*cm)
        
        story = []
        
        story.append(Paragraph(title, self.styles['ChineseTitle']))
        story.append(Paragraph(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", self.styles['ChineseBody']))
        story.append(Spacer(1, 20))
        
        summary = analysis_results.get('summary', {})
        story.append(Paragraph("一、总体概况", self.styles['ChineseHeading']))
        
        summary_data = [
            ['指标', '数值'],
            ['总销售额', f"¥{summary.get('total_sales', 0):,.2f}"],
            ['总订单数', f"{summary.get('total_orders', 0):,}"],
            ['总用户数', f"{summary.get('total_users', 0):,}"],
            ['平均客单价', f"¥{summary.get('avg_order_value', 0):,.2f}"],
            ['总销量', f"{summary.get('total_quantity', 0):,}"],
        ]
        
        summary_table = Table(summary_data, colWidths=[4*cm, 6*cm])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ]))
        story.append(summary_table)
        story.append(Spacer(1, 20))
        
        if charts:
            story.append(Paragraph("二、可视化图表", self.styles['ChineseHeading']))
            for chart_path in charts:
                if os.path.exists(chart_path):
                    try:
                        img = Image(chart_path, width=15*cm, height=8*cm)
                        story.append(img)
                        story.append(Spacer(1, 10))
                    except Exception:
                        pass
        
        text_report = self.generate_text_report(analysis_results)
        
        story.append(PageBreak())
        story.append(Paragraph("三、详细分析报告", self.styles['ChineseHeading']))
        
        for line in text_report.split('\n'):
            if line.strip():
                if line.startswith('一、') or line.startswith('二、') or line.startswith('三、') or \
                   line.startswith('四、') or line.startswith('五、') or line.startswith('六、') or \
                   line.startswith('七、'):
                    story.append(Paragraph(line, self.styles['ChineseHeading']))
                elif line.startswith('-') * 10:
                    story.append(Spacer(1, 5))
                elif line.startswith('=') * 10:
                    story.append(Spacer(1, 10))
                else:
                    story.append(Paragraph(line, self.styles['ChineseBody']))
        
        doc.build(story)
        
        return filepath, filename
    
    def save_report_to_db(self, title, content, start_date, end_date, summary, pdf_path=None):
        """保存报告到数据库"""
        report = AnalysisReport.objects.create(
            title=title,
            content=content,
            start_date=start_date,
            end_date=end_date,
            total_sales=summary.get('total_sales', 0),
            total_orders=summary.get('total_orders', 0),
            total_users=summary.get('total_users', 0),
            avg_order_value=summary.get('avg_order_value', 0),
        )
        
        if pdf_path:
            report.pdf_file.name = pdf_path
            report.save()
        
        return report
