# test_send.py
import datetime
import os
from email_sender import emailto, test_email_config


def find_latest_files(patterns, directory='.'):
    """
    查找指定目录下以特定模式开头的最新文件
    
    参数:
        patterns: 文件开头模式列表
        directory: 查找目录
    
    返回:
        找到的最新文件路径列表
    """
    latest_files = []
    
    for pattern in patterns:
        # 获取目录下所有以pattern开头的文件
        matching_files = []
        for filename in os.listdir(directory):
            file_path = os.path.join(directory, filename)
            if os.path.isfile(file_path) and filename.startswith(pattern):
                # 获取文件的修改时间
                mod_time = os.path.getmtime(file_path)
                matching_files.append((file_path, mod_time))
        
        # 如果找到了匹配的文件，按修改时间排序，取最新的
        if matching_files:
            # 按修改时间降序排序
            matching_files.sort(key=lambda x: x[1], reverse=True)
            # 添加最新的文件路径
            latest_files.append(matching_files[0][0])
            print(f"找到最新的{pattern}文件: {os.path.basename(matching_files[0][0])}")
        else:
            print(f"未找到以{pattern}开头的文件")
    
    return latest_files


# 修改main函数，添加patterns参数，设置默认值
# 这样当没有传入参数时，仍能使用默认值保持向后兼容
# 同时，当从crontab.py调用时，可以接收search_texts参数

def main(patterns=None):
    # 测试邮箱配置
    print("正在测试邮箱配置...")
    if not test_email_config():
        print("请先修复邮箱配置问题，再尝试发送邮件。")
        return
    
    # 设置收件人邮箱
    recipient_email = ["receiver1@web.com","receiver2@qq.com","receiver3@163.com"]
    
    # 设置发送时间（由于使用立即发送，这个时间会被忽略，但仍需提供一个有效的datetime对象）
    send_time = datetime.datetime.now()
    
    # 获取当前日期，格式为年月日
    current_date = datetime.datetime.now().strftime("%Y%m%d")
    
    # 设置邮件主题："手机"+当前日期（年月日格式）
    email_subject = f"手机{current_date}"
    
    # 查找最新的文件
    # 如果没有传入patterns参数，使用默认值
    if patterns is None:
        patterns = ["华为手机", "苹果手机"]
    attachments = find_latest_files(patterns, os.getcwd())
    
    # 设置邮件内容：附件文件名，多个附件则编号从1开始，分行显示
    if attachments:
        email_body = ""
        for i, attachment in enumerate(attachments, 1):
            email_body += f"{i}. {os.path.basename(attachment)}\n"
    else:
        email_body = "未找到任何附件文件。"
    
    # 调用emailto方法，设置isinstant=True表示立即发送
    result = emailto(
        mail_addr=recipient_email,
        send_time=send_time,
        isinstant=True,
        subject=email_subject,
        body=email_body,
        attachments=attachments  # 添加附件
    )
    
    # 输出发送结果
    if result:
        print("邮件发送测试完成")
    else:
        print("邮件发送测试失败")


if __name__ == "__main__":
    main()