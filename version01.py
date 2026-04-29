import requests
from bs4 import BeautifulSoup
import re


def fetch_html_content(url, cookies=None, headers=None):
    """通过URL和Cookie获取网页内容"""
    try:
        default_headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/137.0.0.0 Safari/537.36',
        }
        req_headers = {**default_headers, **(headers or {})}

        print(f"正在请求URL: {url}")
        response = requests.get(url, cookies=cookies, headers=req_headers, timeout=15)
        response.raise_for_status()

        if not response.encoding or response.encoding == 'ISO-8859-1':
            response.encoding = response.apparent_encoding

        print(f"请求成功，状态码: {response.status_code}")
        return response.text
    except requests.exceptions.RequestException as e:
        print(f"请求网页时出错: {e}")
        return None


def extract_questions_answers(html_content):
    """从HTML内容中提取题目和答案"""
    if not html_content:
        return "", ""

    soup = BeautifulSoup(html_content, 'html.parser')

    title_element = soup.find('h2', class_='mark_title')
    title = title_element.text.strip() if title_element else "作业题目"

    questions_text = f"{title}\n\n"
    answers_text = f"{title} - 答案\n\n"

    question_elements = soup.find_all('div', class_='questionLi')

    print(f"共找到 {len(question_elements)} 道题目")

    for idx, question_div in enumerate(question_elements, 1):
        question_title = question_div.find('h3', class_='mark_name')
        if not question_title:
            continue

        question_text = question_title.text
        question_text = re.sub(rf'^{idx}\.\s*\([^)]+\)', '', question_text).strip()

        questions_text += f"{idx}. {question_text}\n"

        options = question_div.find_all('li', class_='workTextWrap')
        for option in options:
            option_text = option.get_text(strip=True)
            formula_img = option.find('img', class_='ans-formula-moudle')
            if formula_img and 'data' in formula_img.attrs:
                try:
                    import json
                    formula_data = json.loads(formula_img['data'])
                    if 'formula' in formula_data:
                        option_text = formula_data['formula']
                except:
                    pass
            questions_text += f"   {option_text}\n"
        questions_text += "\n"

        answer_div = question_div.find('div', class_='mark_answer')
        if answer_div:
            correct_answer_span = answer_div.find('span', class_='rightAnswerContent')
            if correct_answer_span:
                correct_answer = correct_answer_span.text.strip()
                answers_text += f"{idx}. 正确答案: {correct_answer}\n"

    return questions_text, answers_text


def save_to_file(content, filename):
    """将内容保存到文件"""
    try:
        with open(filename, 'w', encoding='utf-8') as file:
            file.write(content)
        print(f"内容已成功保存到 {filename}")
    except Exception as e:
        print(f"保存文件时出错: {e}")


def parse_cookie_string(cookie_str):
    """将Cookie字符串解析为字典"""
    if not cookie_str:
        return {}

    cookies = {}
    for cookie in cookie_str.split(';'):
        if '=' in cookie:
            key, value = cookie.strip().split('=', 1)
            cookies[key] = value
    return cookies


if __name__ == "__main__":
    # ========== 配置参数（替换为实际值）==========
    # TARGET_URL = "https://mooc1.chaoxing.com/mooc-ans/mooc2/work/view?courseId=YOUR_COURSE_ID&classId=YOUR_CLASS_ID&cpi=YOUR_CPI&workId=YOUR_WORK_ID&answerId=YOUR_ANSWER_ID&enc=YOUR_ENC"
    # COOKIE_STRING = "your_cookie_here"

    TARGET_URL = ""
    COOKIE_STRING = ""
    QUESTIONS_FILE = "questions.txt"
    ANSWERS_FILE = "answers.txt"

    if not TARGET_URL or not COOKIE_STRING:
        print("请先在代码中配置 TARGET_URL 和 COOKIE_STRING")
        exit(1)

    cookies_dict = parse_cookie_string(COOKIE_STRING)
    html_content = fetch_html_content(TARGET_URL, cookies=cookies_dict)

    if not html_content:
        exit(1)

    questions, answers = extract_questions_answers(html_content)

    save_to_file(questions, QUESTIONS_FILE)
    save_to_file(answers, ANSWERS_FILE)

    print("处理完成!")
