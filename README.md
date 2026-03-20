# 电商销售数据分析可视化系统

基于 Python + Django 框架开发的电商销售数据分析可视化 Web 项目，面向电商运营人员，实现销售数据的上传、多维度分析、可视化展示、分析报告生成。

## 项目架构

```
dianshang-D/
├── ecommerce_analysis/          # Django项目配置
│   ├── __init__.py
│   ├── settings.py              # 项目设置
│   ├── urls.py                  # 主路由配置
│   ├── wsgi.py
│   └── asgi.py
├── sales/                       # 销售数据分析应用
│   ├── __init__.py
│   ├── admin.py                 # 后台管理配置
│   ├── models.py                # 数据模型
│   ├── views.py                 # 视图函数
│   ├── urls.py                  # 应用路由
│   ├── forms.py                 # 表单定义
│   ├── utils.py                 # 数据处理工具
│   ├── charts.py                # 图表生成模块
│   └── report_generator.py      # 报告生成模块
├── templates/                   # 模板文件
│   ├── base.html                # 基础模板
│   └── sales/                   # 销售模块模板
│       ├── index.html
│       ├── data_upload.html
│       ├── data_list.html
│       ├── data_detail.html
│       ├── data_form.html
│       ├── analysis_dashboard.html
│       ├── generate_report.html
│       ├── report_list.html
│       └── report_detail.html
├── static/                      # 静态文件
├── media/                       # 媒体文件
│   ├── uploads/                 # 上传文件
│   ├── charts/                  # 图表文件
│   └── reports/                 # 报告文件
├── manage.py                    # Django管理脚本
├── generate_sample_data.py      # 示例数据生成脚本
├── requirements.txt             # 依赖包列表
└── README.md                    # 项目说明
```

## 功能特性

### 1. 数据上传
- 支持 Excel (.xlsx, .xls) 和 CSV 格式
- 自动字段映射（支持中英文列名）
- 数据清洗和异常值处理
- 上传记录追踪

### 2. 数据管理
- 数据列表展示（分页）
- 多条件筛选（日期、类别、省份、支付方式等）
- 数据详情查看
- 数据编辑和删除
- 批量删除功能

### 3. 多维度分析

#### 时间维度
- 日/周/月销售趋势
- 24小时高峰时段分析

#### 商品维度
- 商品类别销量/销售额排行
- 热销/滞销商品识别

#### 用户维度
- 省份消费分布
- 客单价分析
- 复购率统计

#### 交易维度
- 支付方式占比
- 订单转化分析

### 4. 可视化展示
- 折线图（销售趋势）
- 柱状图（商品排行）
- 饼图（支付方式占比）
- 热力图（地域分布）
- 图表下载功能

### 5. 报告生成
- 自动生成文字版分析报告
- 包含核心指标和运营建议
- 支持导出 PDF 格式

## 环境要求

- Python 3.9+
- Django 4.2+
- 操作系统: Windows / Linux / macOS

## 安装部署

### 1. 创建虚拟环境

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/macOS
source venv/bin/activate
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 数据库迁移

```bash
python manage.py makemigrations
python manage.py migrate
```

### 4. 创建管理员账户

```bash
python manage.py createsuperuser
```

### 5. 生成示例数据（可选）

```bash
python generate_sample_data.py 1000
```

### 6. 启动开发服务器

```bash
python manage.py runserver
```

访问 http://127.0.0.1:8000/ 即可使用系统。

## 使用教程

### 数据上传

1. 点击左侧菜单「数据上传」
2. 选择 Excel 或 CSV 文件
3. 文件需包含以下字段：
   - 订单号 (order_id) - 必填
   - 用户ID (user_id) - 必填
   - 商品类别 (product_category) - 必填
   - 下单时间 (order_time) - 必填
   - 支付金额 (payment_amount) - 必填
   - 销量 (quantity) - 可选，默认1
   - 省份 (province) - 可选
   - 支付方式 (payment_method) - 可选

### 数据管理

1. 点击「数据管理」查看所有数据
2. 使用筛选器按条件过滤
3. 点击操作按钮进行查看/编辑/删除

### 数据分析

1. 点击「数据分析」进入分析仪表盘
2. 使用筛选器选择分析范围
3. 查看各维度分析图表和指标
4. 点击下载按钮保存图表

### 生成报告

1. 点击「生成报告」
2. 设置报告标题和分析周期
3. 点击生成按钮
4. 在报告列表中查看和下载 PDF

## API 接口

系统提供以下 REST API 接口：

| 接口 | 方法 | 说明 |
|------|------|------|
| /api/summary/ | GET | 获取汇总数据 |
| /api/time-trend/ | GET | 获取时间趋势 |
| /api/category/ | GET | 获取商品分析 |
| /api/province/ | GET | 获取省份分析 |
| /api/payment/ | GET | 获取支付分析 |

## 技术栈

- **后端框架**: Django 4.2
- **数据处理**: pandas, numpy
- **可视化**: matplotlib, seaborn, plotly
- **PDF生成**: reportlab
- **前端框架**: Bootstrap 5
- **数据库**: SQLite (可切换 MySQL/PostgreSQL)

## 配置说明

### 修改数据库

在 `ecommerce_analysis/settings.py` 中修改数据库配置：

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'your_database',
        'USER': 'your_username',
        'PASSWORD': 'your_password',
        'HOST': 'localhost',
        'PORT': '3306',
    }
}
```

### 修改密钥

生产环境请修改 `SECRET_KEY`：

```python
SECRET_KEY = 'your-secret-key-here'
```

### 关闭调试模式

生产环境设置：

```python
DEBUG = False
ALLOWED_HOSTS = ['your-domain.com']
```

## 项目截图

系统界面采用 Bootstrap 5 响应式设计，支持 PC 和移动端访问。

## 许可证

MIT License

## 联系方式

如有问题或建议，欢迎提交 Issue。
