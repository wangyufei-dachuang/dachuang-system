# 家庭物资智能管理系统
# 所需依赖包：
# streamlit, pandas, plotly, streamlit-option-menu
# 安装命令：pip install streamlit pandas plotly streamlit-option-menu

import streamlit as st
import sqlite3
import pandas as pd
import plotly.express as px
from datetime import datetime, timedelta
from streamlit_option_menu import option_menu

# 初始化数据库
conn = sqlite3.connect('home_inventory.db')
c = conn.cursor()

# 创建商品表
c.execute('''
CREATE TABLE IF NOT EXISTS inventory (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    barcode TEXT,
    purchase_date DATE NOT NULL,
    shelf_life INTEGER NOT NULL,  -- 保质期（天）
    category TEXT,
    expiry_date DATE
)
''')
conn.commit()

# 预设条形码字典（模拟OCR功能）
barcode_dict = {
    '6921168501014': '可口可乐',
    '6901028002222': '雪碧',
    '6923456789012': '牛奶',
    '6987654321098': '鸡蛋',
    '6912345678901': '土豆',
    '6976543210987': '口红',
    '6954321098765': '面霜',
    '6932109876543': '洗发水',
    '6943210987654': '沐浴露'
}

# 菜谱推荐字典
recipe_dict = {
    '牛奶': ['拿铁', '炖蛋', '奶茶'],
    '鸡蛋': ['番茄炒蛋', '蛋炒饭', '煎蛋'],
    '土豆': ['土豆丝', '土豆泥', '炸薯条'],
    '可口可乐': ['可乐鸡翅', '可乐排骨'],
    '雪碧': ['雪碧鸡翅', '雪碧黄瓜']
}


# 自动分类函数
def categorize_item(name):
    name_lower = name.lower()
    if any(keyword in name_lower for keyword in ['奶', '食', '蛋', '土豆', '可乐', '雪碧']):
        return '食品'
    elif any(keyword in name_lower for keyword in ['口红', '霜', '粉', '妆']):
        return '美妆'
    else:
        return '日用品'


# 计算过期状态
def get_expiry_status(expiry_date):
    today = datetime.now().date()
    if expiry_date < today:
        return '已过期', 'red'
    elif (expiry_date - today).days <= 3:
        return '临期', 'yellow'
    else:
        return '充足', 'green'


# 数据初始化（添加测试数据）
def initialize_data():
    # 检查是否已有数据
    c.execute('SELECT COUNT(*) FROM inventory')
    if c.fetchone()[0] == 0:
        test_data = [
            ('牛奶', '6923456789012', '2024-01-01', 7),
            ('鸡蛋', '6987654321098', '2024-01-02', 14),
            ('土豆', '6912345678901', '2024-01-03', 30),
            ('可口可乐', '6921168501014', '2024-01-04', 365),
            ('口红', '6976543210987', '2024-01-05', 180),
            ('洗发水', '6932109876543', '2024-01-06', 365)
        ]
        for item in test_data:
            name, barcode, purchase_date, shelf_life = item
            category = categorize_item(name)
            # 计算过期日期
            purchase_date_obj = datetime.strptime(purchase_date, '%Y-%m-%d').date()
            expiry_date = purchase_date_obj + timedelta(days=shelf_life)
            c.execute('''
            INSERT INTO inventory (name, barcode, purchase_date, shelf_life, category, expiry_date)
            VALUES (?, ?, ?, ?, ?, ?)
            ''', (name, barcode, purchase_date, shelf_life, category, expiry_date.strftime('%Y-%m-%d')))
        conn.commit()


# 初始化数据
initialize_data()

# 侧边栏导航
with st.sidebar:
    selected = option_menu(
        menu_title="家庭物资管理",
        options=["首页", "智能录入", "智慧管理", "智能推荐"],
        icons=["house", "plus-circle", "list-check", "lightbulb"],
        menu_icon="cast",
        default_index=0,
    )

# 首页
if selected == "首页":
    st.title("家庭物资智能管理系统")
    st.write("欢迎使用家庭物资智能管理系统，帮助您更好地管理家庭物资库存。")

    # 数据可视化
    st.subheader("库存概览")

    # 获取所有数据
    c.execute('SELECT * FROM inventory')
    data = c.fetchall()

    if data:
        # 转换为DataFrame
        df = pd.DataFrame(data,
                          columns=['id', 'name', 'barcode', 'purchase_date', 'shelf_life', 'category', 'expiry_date'])

        # 计算过期状态
        df['status'] = df['expiry_date'].apply(lambda x: get_expiry_status(datetime.strptime(x, '%Y-%m-%d').date())[0])

        # 饼图：类别分布
        st.write("### 类别分布")
        category_counts = df['category'].value_counts()
        fig1 = px.pie(names=category_counts.index, values=category_counts.values, title="各类别库存数量")
        st.plotly_chart(fig1)

        # 柱状图：状态分布
        st.write("### 状态分布")
        status_counts = df['status'].value_counts()
        fig2 = px.bar(x=status_counts.index, y=status_counts.values, title="各状态库存数量")
        st.plotly_chart(fig2)
    else:
        st.write("暂无库存数据")

# 智能录入
elif selected == "智能录入":
    st.title("智能录入")

    # 手动录入表单
    st.subheader("手动录入")
    with st.form(key='manual_input'):
        name = st.text_input("商品名称")
        barcode = st.text_input("条形码")
        purchase_date = st.date_input("购买日期")
        shelf_life = st.number_input("保质期（天）", min_value=1, step=1)
        submit_button = st.form_submit_button(label='添加商品')

    if submit_button:
        # 自动分类
        category = categorize_item(name)
        # 计算过期日期
        expiry_date = purchase_date + timedelta(days=shelf_life)
        # 插入数据
        c.execute('''
        INSERT INTO inventory (name, barcode, purchase_date, shelf_life, category, expiry_date)
        VALUES (?, ?, ?, ?, ?, ?)
        ''', (name, barcode, purchase_date.strftime('%Y-%m-%d'), shelf_life, category,
              expiry_date.strftime('%Y-%m-%d')))
        conn.commit()
        st.success("商品添加成功！")

    # 模拟OCR功能
    st.subheader("模拟OCR录入")
    with st.form(key='ocr_input'):
        barcode_input = st.text_input("请输入条形码")
        ocr_submit = st.form_submit_button(label='识别商品')

    if ocr_submit:
        if barcode_input in barcode_dict:
            product_name = barcode_dict[barcode_input]
            st.success(f"识别成功！商品名称：{product_name}")
            # 自动填充表单
            with st.form(key='auto_fill_form'):
                st.text_input("商品名称", value=product_name, key='auto_name')
                st.text_input("条形码", value=barcode_input, key='auto_barcode')
                auto_purchase_date = st.date_input("购买日期")
                auto_shelf_life = st.number_input("保质期（天）", min_value=1, step=1)
                auto_submit = st.form_submit_button(label='添加商品')

            if auto_submit:
                # 自动分类
                category = categorize_item(product_name)
                # 计算过期日期
                expiry_date = auto_purchase_date + timedelta(days=auto_shelf_life)
                # 插入数据
                c.execute('''
                INSERT INTO inventory (name, barcode, purchase_date, shelf_life, category, expiry_date)
                VALUES (?, ?, ?, ?, ?, ?)
                ''', (product_name, barcode_input, auto_purchase_date.strftime('%Y-%m-%d'), auto_shelf_life, category,
                      expiry_date.strftime('%Y-%m-%d')))
                conn.commit()
                st.success("商品添加成功！")
        else:
            st.error("未找到该条形码对应的商品，请手动录入。")

# 智慧管理
elif selected == "智慧管理":
    st.title("智慧管理")

    # 获取所有数据
    c.execute('SELECT * FROM inventory')
    data = c.fetchall()

    if data:
        # 转换为DataFrame
        df = pd.DataFrame(data,
                          columns=['id', 'name', 'barcode', 'purchase_date', 'shelf_life', 'category', 'expiry_date'])

        # 计算过期状态和剩余天数
        today = datetime.now().date()
        df['expiry_date_obj'] = df['expiry_date'].apply(lambda x: datetime.strptime(x, '%Y-%m-%d').date())
        df['days_left'] = df['expiry_date_obj'].apply(lambda x: (x - today).days)
        df['status'] = df['expiry_date_obj'].apply(lambda x: get_expiry_status(x)[0])
        df['status_color'] = df['expiry_date_obj'].apply(lambda x: get_expiry_status(x)[1])

        # 按类别分组显示
        categories = df['category'].unique()
        for category in categories:
            st.subheader(f"{category}")
            category_df = df[df['category'] == category]

            # 创建表格
            for _, row in category_df.iterrows():
                with st.container():
                    col1, col2, col3, col4, col5 = st.columns([2, 1, 1, 1, 1])
                    col1.write(row['name'])
                    col2.write(row['barcode'])
                    col3.write(row['purchase_date'])
                    col4.write(row['expiry_date'])
                    col5.markdown(f"<span style='color:{row['status_color']}; font-weight:bold'>{row['status']}</span>",
                                  unsafe_allow_html=True)
    else:
        st.write("暂无库存数据")

# 智能推荐
elif selected == "智能推荐":
    st.title("智能推荐")

    # 获取临期商品
    today = datetime.now().date()
    c.execute('SELECT name, expiry_date FROM inventory')
    items = c.fetchall()

    expiring_items = []
    for item in items:
        name, expiry_date_str = item
        expiry_date = datetime.strptime(expiry_date_str, '%Y-%m-%d').date()
        days_left = (expiry_date - today).days
        if 0 < days_left <= 3:
            expiring_items.append(name)

    if expiring_items:
        st.subheader("临期商品推荐")
        for item in expiring_items:
            if item in recipe_dict:
                st.write(f"### {item} (临期)")
                recipes = recipe_dict[item]
                for recipe in recipes:
                    st.write(f"- {recipe}")
            else:
                st.write(f"### {item} (临期)")
                st.write("暂无推荐菜谱")
    else:
        st.write("暂无临期商品")

# 关闭数据库连接
conn.close()
# 这是一个示例 Python 脚本。

# 按 Shift+F10 执行或将其替换为您的代码。
# 按 双击 Shift 在所有地方搜索类、文件、工具窗口、操作和设置。


def print_hi(name):
    # 在下面的代码行中使用断点来调试脚本。
    print(f'Hi, {name}')  # 按 Ctrl+F8 切换断点。


# 按装订区域中的绿色按钮以运行脚本。
if __name__ == '__main__':
    print_hi('PyCharm')

# 访问 https://www.jetbrains.com/help/pycharm/ 获取 PyCharm 帮助
