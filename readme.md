# Goofish Selenium 自动化项目
## 项目简介
这是一个使用Selenium进行自动化操作的项目，主要功能包括：

- 自动搜索指定关键词的商品信息
- 统计商品所属省份的分布情况
- 将统计结果导出为Excel文件
- 通过定时任务定期执行搜索和分析
- 自动发送包含分析结果的邮件
## 项目结构
```
goofish_selenium/
├── __pycache__/           # 编译后的Python文件缓存
├── crontab.py             # 定时任务调度器
├── edge_user_data/        # Edge浏览器用户数据目录
├── edgedriver_win64/      # Edge浏览器驱动
│   ├── Driver_Notes/      # 驱动相关文档
│   └── msedgedriver.exe   # Edge浏览器驱动程序
├── email_sender.py        # 邮件发送功能
├── test_send.py           # 邮件发送测试功能
└── xianyu_search.py       # 商品搜索和数据统计功能
```
## 功能说明
### 1. xianyu_search.py
主要功能：

- 使用Selenium自动化浏览器访问goofish.com网站
- 搜索指定关键词的商品信息
- 收集商品所属省份信息并统计频数
- 将统计结果导出为Excel文件
主要方法：

- get_xianyu(search_text) : 搜索指定关键词并返回按频数排序的省份统计数据
- export_to_excel(data, filename_prefix) : 将统计数据导出到Excel文件
### 2. test_send.py
主要功能：

- 测试邮箱配置是否正确
- 查找指定模式的最新文件作为附件
- 发送包含附件的邮件
主要方法：

- find_latest_files(patterns, directory='.') : 查找指定目录下以特定模式开头的最新文件
- main(patterns=None) : 主函数，发送邮件的入口，支持接收patterns参数
### 3. crontab.py
主要功能：

- 配置定时任务，每周一、三、五上午8:30自动执行搜索任务
- 只有周一执行邮件发送任务
- 支持通过命令行参数立即执行搜索任务
- 记录任务执行日志
主要方法：

- scheduled_task(day_of_week=None) : 定时任务函数
- run_immediate() : 立即执行搜索任务的函数
### 4. email_sender.py
主要功能：

- 提供邮件发送功能
- 支持发送给单个或多个收件人
- 支持立即发送或定时发送
- 支持添加附件
- 支持测试邮箱配置
主要方法：

- test_email_config() : 测试邮箱配置是否正确
- emailto(mail_addr, send_time, isinstant=False, subject=None, body=None, attachments=None) : 发送邮件的主要方法
## 配置说明
### 1. 浏览器驱动配置
在 xianyu_search.py 中配置Edge浏览器驱动路径和用户数据目录：

### 2. 邮箱配置
在 email_sender.py 中配置邮箱服务器信息：



### 3. 搜索关键词配置
在 crontab.py 中配置搜索关键词：

```
search_texts = ['华为手机', '苹果手机']
```
### 4. 定时任务配置
在 crontab.py 中配置定时任务执行时间：

```
# 设置定时任务 - 每周一、三、五上午8:30执行
schedule.every().monday.at("08:30").do(scheduled_task, 
day_of_week='周一')
schedule.every().wednesday.at("08:30").do(scheduled_task, 
day_of_week='周三')
schedule.every().friday.at("08:30").do(scheduled_task, 
day_of_week='周五')
```
## 使用方法
### 1. 直接运行搜索功能
执行 xianyu_search.py 文件可以直接运行搜索功能：

```
python xianyu_search.py
```
### 2. 执行邮件发送测试
执行 test_send.py 文件可以测试邮件发送功能：

```
python test_send.py
```
### 3. 启动定时任务
执行 crontab.py 文件可以启动定时任务调度器：

```
python crontab.py
```
### 4. 立即执行搜索任务
使用 --im 参数可以立即执行搜索任务，不创建计划任务：

```
python crontab.py --im
```
## 参数传递机制
项目实现了从 crontab.py 向 test_send.py 传递参数的功能：

- crontab.py 中的 search_texts 变量存储搜索关键词列表
- 在 crontab.py 中调用 send_email_main(search_texts) 时，将 search_texts 作为参数传递
- test_send.py 中的 main(patterns=None) 函数接收参数，用于定义查找附件文件的模式