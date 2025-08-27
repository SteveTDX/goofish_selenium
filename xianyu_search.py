from selenium import webdriver
from selenium.webdriver.edge.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import os
from collections import Counter
import pandas as pd
import datetime

# 配置参数
# 原代码：
# WEBDRIVER_PATH = r'D:\SF\pythonworkspace\goofish\xianyu_selenium\edgedriver_win64\msedgedriver.exe'
# USER_DATA_DIR = r'D:\SF\pythonworkspace\goofish\xianyu_selenium\edge_user_data'

# 修改为相对路径：
WEBDRIVER_PATH = os.path.join(os.path.dirname(__file__), 'edgedriver_win64', 'msedgedriver.exe')
USER_DATA_DIR = os.path.join(os.path.dirname(__file__), 'edge_user_data')


def get_xianyu(search_text):
    """
    搜索闲鱼商品并返回按频数排序的省份统计数据
    
    参数:
        search_text: 搜索关键词
        
    返回:
        sorted_provinces: 按频数降序排序的省份统计列表，每个元素为(省份名称, 频数)元组
    """
    driver = None
    try:
        # 配置浏览器持久化存储
        options = webdriver.EdgeOptions()
        options.add_argument(f'user-data-dir={USER_DATA_DIR}')
        
        # 创建用户数据目录（如果不存在）
        if not os.path.exists(USER_DATA_DIR):
            os.makedirs(USER_DATA_DIR)
        
        service = Service(WEBDRIVER_PATH)
        # 使用配置了持久化存储的浏览器实例
        if os.path.exists(USER_DATA_DIR):
            driver = webdriver.Edge(service=service, options=options)
        else:
            driver = webdriver.Edge(service=service)
        
        # 打开goofish.com
        driver.get('https://goofish.com')
        driver.maximize_window()
        
        # 等待页面加载
        time.sleep(5)
        
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CLASS_NAME, 'search-input--WY2l9QD3'))
        )
        
        # 定位搜索输入框并输入关键词
        search_input = driver.find_element(By.CLASS_NAME, 'search-input--WY2l9QD3')
        search_input.send_keys(search_text)
        
        # 定位并点击搜索按钮
        search_button = driver.find_element(By.CLASS_NAME, 'search-icon--bewLHteU')
        search_button.click()
        
        # 等待搜索结果加载
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CLASS_NAME, 'search-select-title--zzthyzLG'))
        )
        
        # 定位并点击筛选下拉菜单
        filter_titles = driver.find_elements(By.CLASS_NAME, 'search-select-title--zzthyzLG')
        for title in filter_titles:
            if title.text == '新发布':
                print("找到新发布")
                title.click()
                break
        
        # 等待筛选选项加载
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CLASS_NAME, 'search-select-item--H_AJBURX'))
        )
        
        # 查找并点击"7天内"选项
        filter_items = driver.find_elements(By.CLASS_NAME, 'search-select-item--H_AJBURX')
        for item in filter_items:
            print("a"+item.text+"a")
            if item.text == '7天内':
                print(item.text)
                item.click()
                break
         
        # 等待筛选结果加载
        time.sleep(5)
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CLASS_NAME, 'search-pagination-page-box--AbqmJFFp'))
        )
        
        # 获取搜索结果的页数
        pagination_boxes = driver.find_elements(By.CLASS_NAME, 'search-pagination-page-box--AbqmJFFp')
        page_numbers = []
        for box in pagination_boxes:
            try:
                page_num = int(box.text)
                page_numbers.append(page_num)
            except ValueError:
                continue
        
        max_page = max(page_numbers) if page_numbers else 1
        current_page = 1
        
        # 初始化存储列表
        goods_provinces = []
        
        while current_page <= max_page:
            # 等待当前页面加载完成
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.CLASS_NAME, 'feeds-item-wrap--rGdH_KoF'))
            )
            
            # 遍历当前页面的所有商品
            goods_items = driver.find_elements(By.CLASS_NAME, 'feeds-item-wrap--rGdH_KoF')
            
            for item in goods_items:
                try:
                    # 获取商品内容区域
                    content = item.find_element(By.CLASS_NAME, 'feeds-content--blv39SOi')
                    
                    # 查找class以row1开头的子元素
                    row1 = content.find_element(By.CSS_SELECTOR, '[class^="row1"]')
                    goods_title = row1.get_attribute('title')
                    
                    # 判断商品标题是否包含"免税"或"免s"，如果不包含则跳过
                    if "全新" not in goods_title and "自用" not in goods_title:
                        continue
                    
                    # 查找class以row4开头的子元素
                    row4 = content.find_element(By.CSS_SELECTOR, '[class^="row4"]')
                    # 查找卖家信息元素
                    seller_info = row4.find_element(By.CLASS_NAME, 'seller-text-wrap--yZYFxBkK')
                    goods_province = seller_info.get_attribute('title')
                    
                    # 添加到列表
                    goods_provinces.append(goods_province)
                except Exception as e:
                    print(f"处理商品时出错: {e}")
                    continue
            
            # 检查是否有下一页
            if current_page < max_page:
                print("当前页"+str(current_page))
                print("max_page"+str(max_page))
                
                try:
                    next_button = driver.find_elements(By.CLASS_NAME, 'search-pagination-arrow-container--lt2kCP6J')
                    # 检查是否有disabled属性
                    if not next_button[1].get_attribute('disabled'):
                        next_button[1].click()
                        current_page += 1
                        # 等待页面加载
                        time.sleep(10)
                    else:
                        break
                except Exception as e:
                    print(f"点击下一页时出错: {e}")
                    break
            else:
                break
        
        # 使用Counter进行计数并排序
        province_counts = Counter(goods_provinces)
        sorted_provinces = sorted(province_counts.items(), key=lambda x: x[1], reverse=True)
        
        return sorted_provinces
        
    except Exception as e:
        print(f"程序执行出错: {e}")
        return []
    finally:
        # 关闭浏览器
        if driver:
            driver.quit()


def export_to_excel(data, filename_prefix):
    """
    将省份统计数据导出到Excel文件
    
    参数:
        data: 省份统计数据，格式为[(省份名称, 频数), ...]
        filename_prefix: 文件名前缀
    """
    # 创建DataFrame
    df = pd.DataFrame(data, columns=['省份名称', '频数'])
    
    # 计算日期范围：七天前日期至当日日期
    today = datetime.datetime.now()
    seven_days_ago = today - datetime.timedelta(days=7)
    date_range = seven_days_ago.strftime('%Y%m%d') + '-' + today.strftime('%Y%m%d')
    
    # 在第一列前添加日期范围列
    df.insert(0, '日期范围', date_range)
    
    # 生成包含当前日期和时间的文件名
    current_time = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f'{filename_prefix}_{current_time}.xlsx'
    
    # 导出到Excel
    try:
        df.to_excel(filename, index=False)
        print(f"\n数据已成功导出到文件: {filename}")
    except Exception as e:
        print(f"导出Excel时出错: {e}")


if __name__ == "__main__":
    # 示例用法
    search_text = '化妆品'
    print(f"搜索关键词: {search_text}")
    
    # 获取省份统计数据
    sorted_provinces = get_xianyu(search_text)
    
    # 打印结果
    print("\n商品省份分类计数:")
    print("省份名称\t频数")
    print("-----------------------")
    for province, count in sorted_provinces:
        print(f"{province}\t{count}")
    
    # 导出到Excel（如果有数据）
    if sorted_provinces:
        export_to_excel(sorted_provinces, search_text.replace(' ', ''))