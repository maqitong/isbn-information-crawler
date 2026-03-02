import os

import requests
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.edge.service import Service as EdgeService
from webdriver_manager.microsoft import EdgeChromiumDriverManager
import time
import pandas as pd
import logging

# 配置日志
log_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'crawler_error.txt')
logging.basicConfig(
    filename=log_file,
    level=logging.INFO, # 改为 INFO 级别，这样我们可以记录开始和结束
    format='%(asctime)s - %(levelname)s - %(message)s',
    encoding='utf-8'
)


def anit_crawler():
    options = webdriver.EdgeOptions()
    # 禁用自动化栏
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    # 禁用浏览器通知、麦克风和摄像头权限的提示框,保存密码提示框
    options.add_argument("--inprivate")
    # 私人访问
    options.add_experimental_option("prefs", {
        "profile.default_content_setting_values.notifications": 2,
        "profile.default_content_setting_values.media_stream_mic": 2,
        "profile.default_content_setting_values.media_stream_camera": 2,
        'credentials_enable_service': False,
        'profile.password_manager_enabled': False,
    })
    # 反爬虫特征处理
    options.add_argument('--disable-blink-features=AutomationControlled')

    return options


no_result_text = '抱歉，没有找到与关键词相关的商品'


def find_In(driver, ISBN):
    save_dir = './image'
    driver.delete_all_cookies()
    
    total = len(ISBN)
    logging.info(f"开始处理 {total} 个 ISBN")
    
    for index, item in enumerate(ISBN, 1):
        time.sleep(1)
        try:
            logging.info(f"[{index}/{total}] 正在搜索 ISBN: {item}")
            driver.get(f'https://search.dangdang.com/?key={item}')
            if no_result_text in driver.page_source:
                error_msg = f"[{index}/{total}] ISBN {item} 搜索失败: 未找到商品"
                print(error_msg)
                logging.warning(error_msg)
                continue
            # p_name = driver.find_element(By.CSS_SELECTOR, '.p-name a em').text
            p_name = f'{item}'
            p_pic = driver.find_element(By.CSS_SELECTOR, '.line1 a img').get_attribute('src')
            download_In(p_pic, p_name, save_dir)

        except Exception as e:
            error_msg = f"[{index}/{total}] ISBN {item} 处理异常: {e}"
            print(error_msg)
            logging.error(error_msg)
            continue


def download_In(p_pic, p_name, save_dir):
    try:
        img_data = requests.get(p_pic).content

        # 创建单独的文件夹，文件夹名为 ISBN
        target_dir = os.path.join(save_dir, p_name)
        os.makedirs(target_dir, exist_ok=True)

        save_path = os.path.join(target_dir, p_name + ".jpg")
        with open(save_path, 'wb') as f:
            f.write(img_data)
        
        success_msg = f"图片 {p_name} 下载成功,保存路径:{save_path}"
        print(success_msg)
        logging.info(success_msg)
    except Exception as e:
        error_msg = f"图片 {p_name} 下载失败,错误:{e}"
        print(error_msg)
        logging.error(error_msg)


def main():
    ISBN = pd.read_excel('ISBN.xlsx')["ISBN号"].tolist()
    options = anit_crawler()
    
    # 使用 webdriver_manager 自动管理驱动
    try:
        service = EdgeService(EdgeChromiumDriverManager().install())
        driver = webdriver.Edge(options=options, service=service)
    except Exception as e:
        print(f"驱动初始化失败: {e}")
        print("尝试直接启动...")
        driver = webdriver.Edge(options=options)

    find_In(driver, ISBN)

    input('>>>')
    driver.quit()


if __name__ == '__main__':
    main()
