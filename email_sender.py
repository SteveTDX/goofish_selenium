# email_sender.py
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication  # 用于处理附件
import datetime
import time
import os
import logging

# 配置日志
smtp_logger = logging.getLogger("smtp_client")
smtp_logger.setLevel(logging.INFO)
if not smtp_logger.handlers:
    handler = logging.StreamHandler()
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    handler.setFormatter(formatter)
    smtp_logger.addHandler(handler)

# 新浪邮箱SMTP设置常量
SMTP_SERVER = "smtp.sina.com"
SMTP_PORT = 465  # SSL端口
# 从环境变量获取发件人信息，若不存在则使用默认值
SENDER_EMAIL = os.environ.get("SINA_EMAIL", "sender@hotmail.com")
SENDER_PASSWORD = os.environ.get("SINA_EMAIL_PASSWORD", "abcdef123456")
EMAIL_SUBJECT = "闲鱼爬虫邮件"  # 默认邮件主题


def test_email_config():
    """
    测试邮箱配置是否正确
    """
    try:
        server = smtplib.SMTP_SSL(SMTP_SERVER, SMTP_PORT)
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        server.quit()
        print("邮箱配置测试通过！")
        return True
    except smtplib.SMTPAuthenticationError:
        print("邮箱配置测试失败: SMTP认证失败，请检查用户名和密码是否正确。")
        print("重要提示：新浪邮箱需要使用授权码而非登录密码，请到新浪邮箱设置中开启SMTP并获取授权码。")
        return False
    except Exception as e:
        print(f"邮箱配置测试失败: {str(e)}")
        return False


def emailto(mail_addr, send_time: datetime.datetime, isinstant: bool = False, subject: str = None, body: str = None, attachments: list = None):
    """
    发送邮件到指定邮箱或邮箱列表
    
    参数:
        mail_addr: 收件人邮箱地址（字符串）或邮箱地址列表（列表）
        send_time: 发送时间（当isinstant为False时使用）
        isinstant: 是否立即发送，True为立即发送，False为按照send_time发送
        subject: 邮件主题，可选，默认为EMAIL_SUBJECT
        body: 邮件正文，可选，默认为包含发送时间的文本
        attachments: 附件文件路径列表，可选
    """
    # 验证邮箱地址格式
    recipients = []
    if isinstance(mail_addr, str):
        if '@' not in mail_addr:
            smtp_logger.error("错误：无效的邮箱地址")
            return False
        recipients = [mail_addr]
    elif isinstance(mail_addr, list):
        for addr in mail_addr:
            if not isinstance(addr, str) or '@' not in addr:
                smtp_logger.error(f"错误：无效的邮箱地址 '{addr}'")
                return False
        recipients = mail_addr
    else:
        smtp_logger.error("错误：mail_addr必须是字符串或列表类型")
        return False
    
    # 根据isinstant参数决定是否等待到指定时间
    if not isinstant:
        current_time = datetime.datetime.now()
        if send_time > current_time:
            wait_seconds = (send_time - current_time).total_seconds()
            smtp_logger.info(f"等待 {wait_seconds:.2f} 秒后发送邮件...")
            time.sleep(wait_seconds)
    else:
        smtp_logger.info("立即发送邮件...")
        # 立即发送时，更新send_time为当前时间
        send_time = datetime.datetime.now()
    
    # 创建邮件内容
    message = MIMEMultipart()
    message["From"] = SENDER_EMAIL
    message["To"] = ', '.join(recipients)  # 将所有收件人地址用逗号连接
    message["Subject"] = subject if subject else EMAIL_SUBJECT
    
    # 邮件正文
    if body:
        email_body = body
    else:
        email_body = f"这是一封自动发送的邮件，发送时间: {send_time.strftime('%Y-%m-%d %H:%M:%S')}"
    message.attach(MIMEText(email_body, "plain"))
    
    # 添加附件
    if attachments:
        for file_path in attachments:
            if os.path.isfile(file_path):
                try:
                    with open(file_path, 'rb') as file:
                        part = MIMEApplication(file.read(), Name=os.path.basename(file_path))
                        part['Content-Disposition'] = f'attachment; filename="{os.path.basename(file_path)}"'
                        message.attach(part)
                    smtp_logger.info(f"添加附件成功: {os.path.basename(file_path)}")
                except Exception as e:
                    smtp_logger.error(f"添加附件失败 {file_path}: {str(e)}")
            else:
                smtp_logger.warning(f"附件文件不存在: {file_path}")
    
    try:
        # 连接SMTP服务器并发送邮件，设置超时时间为30秒
        server = smtplib.SMTP_SSL(SMTP_SERVER, SMTP_PORT, timeout=30)
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        server.sendmail(SENDER_EMAIL, recipients, message.as_string())
        server.quit()
        smtp_logger.info(f"邮件已成功发送到 {', '.join(recipients)}")
        return True
    except smtplib.SMTPAuthenticationError:
        smtp_logger.error("发送邮件失败: SMTP认证失败")
        smtp_logger.error("重要提示：新浪邮箱需要使用授权码而非登录密码，请到新浪邮箱设置中开启SMTP并获取授权码。")
        smtp_logger.error("常见问题: 535认证失败通常是因为密码错误或未使用授权码。")
        return False
    except smtplib.SMTPException as e:
        smtp_logger.error(f"发送邮件失败 (SMTP错误): {str(e)}")
        return False
    except Exception as e:
        smtp_logger.error(f"发送邮件失败: {str(e)}")
        return False

# 示例用法
if __name__ == "__main__":
    # 先测试邮箱配置
    print("正在测试邮箱配置...")
    if test_email_config():
        print("\n邮箱配置测试通过，可以继续使用。\n")
        
        # 单个收件人
        single_recipient = "recipient@example.com"
        # 多个收件人列表
        multiple_recipients = ["recipient1@example.com", "recipient2@example.com"]
        # 设置为当前时间后1分钟发送
        send_time = datetime.datetime.now() + datetime.timedelta(minutes=1)
        
        # 示例1：延迟发送给单个收件人
        print("示例1：延迟发送给单个收件人")
        emailto(single_recipient, send_time, isinstant=False)
        
        # 示例2：立即发送给单个收件人
        print("\n示例2：立即发送给单个收件人")
        emailto(single_recipient, send_time, isinstant=True)
        
        # 示例3：立即发送给多个收件人
        print("\n示例3：立即发送给多个收件人")
        emailto(multiple_recipients, send_time, isinstant=True)
        
        # 示例4：立即发送带附件的邮件给多个收件人
        print("\n示例4：立即发送带附件的邮件给多个收件人")
        # 假设当前目录有一个示例文件
        sample_file = "sample.txt"
        # 如果文件不存在，创建一个示例文件
        if not os.path.isfile(sample_file):
            with open(sample_file, 'w') as f:
                f.write("这是一个示例附件文件")
        emailto(multiple_recipients, send_time, isinstant=True, 
               subject="带附件的测试邮件", 
               body="这是一封带附件的测试邮件",
               attachments=[sample_file])
    else:
        print("\n请先修复邮箱配置问题，再使用此脚本。")