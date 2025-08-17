import re
from datetime import datetime

from DrissionPage import Chromium
from pydantic import BaseModel


class Result(BaseModel):
    code: str = "-200"
    msg: str = "程序异常获取价格失败"
    price: str = "0.0"
    request_time: str = "0.0"
    response_time: str = "0.0"


def parse_gmgn(coin_address: str) -> Result:
    print(">>> parse_gmgn begin...")

    time: str = datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]
    browser = Chromium()
    browser.set.retry_times(1)
    tab = browser.latest_tab
    url: str = "https://gmgn.ai/sol/token/"
    url = url.__add__(coin_address)

    tab.get(url)

    # 尝试多种选择器策略
    selectors = [
        # 方法1：通过包含价格符号的文本
        'text:$',
        # 方法2：通过样式属性
        '@style:color: rgb(129, 214, 166)',
        # 方法3：通过font-semibold类
        '.font-semibold',
        # 方法4：通过text-开头的类（使用原始字符串避免转义问题）
        r'.text-\[18px\]',
        # 方法5：通过XPath
        'xpath://div[contains(@class, "font-semibold") and contains(text(), "$")]'
    ]

    ele = None
    for i, selector in enumerate(selectors, 1):
        try:
            print(f"尝试选择器 {i}: {selector}")
            if selector.startswith('text:'):
                # 查找包含特定文本的元素
                elements = tab.eles(selector)
                for element in elements:
                    if '$' in element.text and '0.' in element.text:
                        ele = element
                        break
            else:
                ele = tab.ele(selector, timeout=2)

            if ele and ele.text:
                print(f"找到元素，选择器: {selector}")
                print(f">>> price: {ele.text}")
                break

        except Exception as e:
            print(f"选择器 {i} 失败: {e}")
            continue

    result: Result = Result()

    if ele is not None:
        print("所有选择器都未找到目标元素")
        # 输出页面标题用于调试
        print(f"页面标题: {tab.title}")
        result.code = 200
        price: str = ele.text
        result.price = expand_gmgn_price(price)
        result.request_time = time
        result.msg = "获取价格成功"
        result.response_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]

    browser.quit()

    print(">>> parse_gmgn end")
    return result


# 下角标数字映射
SUBSCRIPT_MAP = {chr(0x2080 + i): str(i) for i in range(10)}


def expand_gmgn_price(raw: str) -> str:
    """将含下角标数字的价格字符串展开成标准数字字符串"""

    # 1. 替换下角标为对应数字字符
    def subscript_to_zeros(match):
        # 把下角标字符转换成数字字符串
        digits = ''.join(SUBSCRIPT_MAP.get(ch, '') for ch in match.group())
        count = int(digits) if digits else 0
        return '0' * count  # 插入 count 个 '0'

    # 去掉货币符号和空格
    s = raw.strip().replace('−', '-')

    # 2. 替换所有下角标序列
    s = re.sub(r'[\u2080-\u2089]+', subscript_to_zeros, s)

    # 3. 保留数字、小数点和负号
    s = re.sub(r'[^0-9.\-]', '', s)

    # 4. 处理多余的小数点（只保留第一个）
    if s.count('.') > 1:
        head, *rest = s.split('.')
        s = head + '.' + ''.join(rest)

    return s

