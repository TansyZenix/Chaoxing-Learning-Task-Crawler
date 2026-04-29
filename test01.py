import requests
from bs4 import BeautifulSoup
import re
from docx import Document
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
from docx.shared import Pt
from docx.oxml.ns import qn
from datetime import datetime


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


def extract_questions_answers(html_content, assignment_title):
    """从HTML内容中提取题目和答案"""
    if not html_content:
        return "", ""

    soup = BeautifulSoup(html_content, 'html.parser')

    title = assignment_title or "作业题目"

    questions_text = f"{title}\n\n"
    answers_text = f"{title} - 答案\n\n"

    question_elements = soup.find_all('div', class_='questionLi')

    print(f"作业《{title}》共找到 {len(question_elements)} 道题目")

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


def set_font(run, font_name="微软雅黑", size=12, is_bold=False):
    """设置文本字体样式"""
    run.font.name = font_name
    run._element.rPr.rFonts.set(qn('w:eastAsia'), font_name)
    run.font.size = Pt(size)
    run.font.bold = is_bold


def create_docx_document(assignment_list, cookies_dict, base_url, questions_filename="所有作业题目.docx",
                         answers_filename="所有作业答案.docx"):
    """创建并保存题目和答案两个独立的DOCX文档"""
    questions_doc = Document()
    questions_doc.add_heading('作业题目汇总', level=1)
    questions_doc.paragraphs[0].alignment = WD_PARAGRAPH_ALIGNMENT.CENTER

    answers_doc = Document()
    answers_doc.add_heading('作业答案汇总', level=1)
    answers_doc.paragraphs[0].alignment = WD_PARAGRAPH_ALIGNMENT.CENTER

    now = datetime.now()
    time_text = f"生成时间: {now.strftime('%Y年%m月%d日 %H:%M:%S')}"

    for doc in [questions_doc, answers_doc]:
        title_paragraph = doc.paragraphs[0]
        for run in title_paragraph.runs:
            set_font(run, font_name="微软雅黑", size=16, is_bold=True)

    questions_time_para = questions_doc.add_paragraph(time_text)
    questions_time_para.alignment = WD_PARAGRAPH_ALIGNMENT.RIGHT
    for run in questions_time_para.runs:
        set_font(run)

    answers_time_para = answers_doc.add_paragraph(time_text)
    answers_time_para.alignment = WD_PARAGRAPH_ALIGNMENT.RIGHT
    for run in answers_time_para.runs:
        set_font(run)

    questions_doc.add_paragraph("\n")
    answers_doc.add_paragraph("\n")

    for assignment_params in assignment_list:
        if len(assignment_params) >= 4:
            work_id, answer_id, enc, assignment_title = assignment_params
        else:
            work_id, answer_id, enc = assignment_params
            assignment_title = f"作业_{work_id}"

        para = f"&workId={work_id}&answerId={answer_id}&enc={enc}"
        target_url = base_url + para

        html_content = fetch_html_content(target_url, cookies=cookies_dict)
        if not html_content:
            print(f"警告: 无法获取作业《{assignment_title}》的内容，跳过该作业")
            continue

        questions_text, answers_text = extract_questions_answers(html_content, assignment_title)
        if not questions_text:
            print(f"警告: 作业《{assignment_title}》没有找到题目内容，跳过该作业")
            continue

        questions_doc.add_heading(assignment_title, level=2)
        questions_doc.paragraphs[-1].alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
        for run in questions_doc.paragraphs[-1].runs:
            set_font(run, size=14, is_bold=True)

        questions_para = questions_doc.add_paragraph()
        for line in questions_text.split('\n'):
            if line.strip():
                run = questions_para.add_run(line + '\n')
                set_font(run)

        answers_doc.add_heading(assignment_title, level=2)
        answers_doc.paragraphs[-1].alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
        for run in answers_doc.paragraphs[-1].runs:
            set_font(run, size=14, is_bold=True)

        answers_para = answers_doc.add_paragraph()
        for line in answers_text.split('\n'):
            if line.strip():
                run = answers_para.add_run(line + '\n')
                set_font(run)

        if assignment_params != assignment_list[-1]:
            questions_doc.add_page_break()
            answers_doc.add_page_break()

        print(f"已添加作业《{assignment_title}》到题目和答案文档")

    try:
        questions_doc.save(questions_filename)
        print(f"所有作业题目已成功保存到 {questions_filename}")

        answers_doc.save(answers_filename)
        print(f"所有作业答案已成功保存到 {answers_filename}")
    except Exception as e:
        print(f"保存DOCX文档时出错: {e}")


if __name__ == "__main__":
    # ========== 配置参数（替换为实际值）==========
    # COOKIE_STRING = "your_cookie_here"
    # BASE_URL = "https://mooc1.chaoxing.com/mooc-ans/mooc2/work/view?courseId=YOUR_COURSE_ID&classId=YOUR_CLASS_ID&cpi=YOUR_CPI"
    #
    # assignment_list = [
    #     ['workId1', 'answerId1', 'enc_token1', '作业1 名称'],
    #     ['workId2', 'answerId2', 'enc_token2', '作业2 名称'],
    # ]

    COOKIE_STRING = ""
    BASE_URL = ""
    assignment_list = []
    QUESTIONS_FILENAME = "所有作业题目.docx"
    ANSWERS_FILENAME = "所有作业答案.docx"

    if not COOKIE_STRING or not BASE_URL or not assignment_list:
        print("请先在代码中配置 COOKIE_STRING、BASE_URL 和 assignment_list")
        exit(1)

    cookies_dict = parse_cookie_string(COOKIE_STRING)
    create_docx_document(assignment_list, cookies_dict, BASE_URL, QUESTIONS_FILENAME, ANSWERS_FILENAME)

    print("所有作业处理完成!")
