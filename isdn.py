import os

import requests
from selenium import webdriver
from selenium.webdriver.common.by import By
import time
import pandas as pd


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
    results = []
    for item in ISBN:
        time.sleep(1)
        try:
            driver.get(f'https://search.dangdang.com/?key={item}')
            if no_result_text in driver.page_source:
                print(f"ISBN {item} 搜索失败")
                continue

            p_name = f'ISBN{item}'
            p_pic = driver.find_element(By.CSS_SELECTOR, '.line1 a img').get_attribute('src')

            # 获取价格
            price_element = driver.find_element(By.CSS_SELECTOR, '.search_pre_price')
            price = price_element.text.strip()

            download_In(p_pic, p_name, save_dir)

            results.append({'ISBN': item, 'Price': price})
            print(f"ISBN {item} 价格: {price}")

        except Exception as e:
            print(f"ISBN {item} 搜索失败,错误:{e}")
            continue

    return results


def download_In(p_pic, p_name, save_dir):
    try:
        img_data = requests.get(p_pic).content
        save_path = os.path.join(save_dir, p_name + ".jpg")
        with open(save_path, 'wb') as f:
            f.write(img_data)
        # print(f"图片 {p_name} 下载成功,保存路径:{save_path}")
    except Exception as e:
        print(f"图片 {p_name} 下载失败,错误:{e}")


def main():
    ISBN = pd.read_excel('ISBN.xlsx')["ISBN号"].tolist()
    options = anit_crawler()
    driver = webdriver.Edge(options=options)

    results = find_In(driver, ISBN)

    # 将结果保存到 Excel 文件
    df = pd.DataFrame(results)
    save_path = os.path.join(os.path.dirname(__file__), 'results.xlsx')
    df.to_excel(save_path, index=False)

    input('>>>')
    driver.quit()


if __name__ == '__main__':
    main()
