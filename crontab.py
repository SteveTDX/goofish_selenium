from xianyu_search import get_xianyu, export_to_excel
from test_send import main as send_email_main  # 导入test_send.py中的main方法
import schedule
import time
import logging
from datetime import datetime
import argparse

# 配置日志
logging.basicConfig(level=logging.INFO, 
                    format='%(asctime)s - %(levelname)s - %(message)s',
                    filename='crontab.log',
                    filemode='a')
logger = logging.getLogger(__name__)
search_texts = ['华为手机', '苹果手机']
# 定义任务函数
def scheduled_task(day_of_week=None):
    """定时任务函数，每周一、三、五上午8点30分执行，其中周三/周五不发送邮件"""
    try:
        # 如果没有传入星期几参数，从当前时间获取
        if day_of_week is None:
            current_day = datetime.now().weekday()  # 0=周一, 1=周二, ..., 6=周日
            # 映射数字到星期名称
            day_names = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']
            day_of_week = day_names[current_day]
            
        logger.info(f"开始执行{day_of_week}的定时任务")
        
        # 定义搜索关键词数组
        
        
        # 遍历所有搜索关键词
        for search_text in search_texts:
            try:
                logger.info(f"开始搜索关键词: {search_text}")
                result = get_xianyu(search_text)
                
                # 导出数据到Excel
                if result:
                    logger.info(f"搜索 '{search_text}' 完成，共获取到{len(result)}个省份数据")
                    # 使用搜索关键词作为文件名前缀（移除空格）
                    filename_prefix = search_text.replace(' ', '')
                    export_to_excel(result, filename_prefix)
                    logger.info(f"数据已成功导出到Excel文件: {filename_prefix}_*.xlsx")
                else:
                    logger.warning(f"搜索 '{search_text}' 未获取到任何数据")
                    
            except Exception as e:
                logger.error(f"处理搜索关键词 '{search_text}' 时发生错误: {str(e)}")
                # 继续处理下一个关键词，不中断整个任务
                continue
        # 在scheduled_task函数中，修改send_email_main()的调用方式
        
        # 只有周一执行邮件发送任务，周三和周五不发送邮件
        if day_of_week == '周一':
            logger.info("开始执行邮件发送任务")
            # 将search_texts作为参数传递给send_email_main函数
            send_email_main(search_texts)
            logger.info("邮件发送任务执行完成")
        else:
            logger.info(f"{day_of_week}不执行邮件发送任务")
            
    except Exception as e:
        logger.error(f"执行{day_of_week}的定时任务时发生错误: {str(e)}")

# 定义立即执行任务的函数
def run_immediate():
    """立即执行get_xianyu()函数，不创建计划任务"""
    logger.info("接收到--im参数，立即执行get_xianyu()函数")
    
    
    
    # 遍历所有搜索关键词
    for search_text in search_texts:
        try:
            logger.info(f"立即搜索关键词: {search_text}")
            result = get_xianyu(search_text)
            
            # 导出数据到Excel
            if result:
                logger.info(f"搜索 '{search_text}' 完成，共获取到{len(result)}个省份数据")
                # 使用搜索关键词作为文件名前缀（移除空格）
                filename_prefix = search_text.replace(' ', '')
                export_to_excel(result, filename_prefix)
                logger.info(f"数据已成功导出到Excel文件: {filename_prefix}_*.xlsx")
            else:
                logger.warning(f"搜索 '{search_text}' 未获取到任何数据")
                
        except Exception as e:
            logger.error(f"处理搜索关键词 '{search_text}' 时发生错误: {str(e)}")
            # 继续处理下一个关键词，不中断整个任务
            continue
    
    logger.info("立即执行任务完成")

if __name__ == "__main__":
    # 解析命令行参数
    parser = argparse.ArgumentParser(description='闲鱼搜索定时任务')
    parser.add_argument('--im', action='store_true', help='立即执行get_xianyu()，不创建计划任务')
    args = parser.parse_args()
    
    if args.im:
        # 立即执行模式
        run_immediate()
    else:
        # 计划任务模式
        logger.info("定时任务调度器已启动")
        logger.info("每周一、三、五上午8:30将自动执行搜索任务")
        logger.info("注意：只有周一的任务会发送邮件，周三和周五的任务不发送邮件")
        logger.info(f"当前配置的搜索关键词: {search_texts}")
        
        # 设置定时任务 - 每周一、三、五上午8:30执行
        schedule.every().monday.at("08:30").do(scheduled_task, day_of_week='周一')
        schedule.every().wednesday.at("08:30").do(scheduled_task, day_of_week='周三')
        schedule.every().friday.at("08:30").do(scheduled_task, day_of_week='周五')
        
        # 添加一条立即执行一次的任务（用于测试）
        #schedule.every(1).seconds.do(scheduled_task).tag('test')
        
        # 运行一次测试任务后取消测试标签的任务
        while True:
            # 检查并执行所有到期的任务
            schedule.run_pending()
            
            # 获取所有任务
            all_jobs = schedule.jobs
            test_jobs = [job for job in all_jobs if 'test' in job.tags]
            
            # 如果测试任务已执行过，则取消测试任务
            if test_jobs and test_jobs[0].last_run:
                schedule.clear('test')
                logger.info("测试任务已执行并取消，现在等待每周一、三、五8:30的定时任务")
                
            # 每秒检查一次
            time.sleep(1)