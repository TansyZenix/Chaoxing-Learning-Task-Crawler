# 超星学习通作业爬取工具

爬取超星学习通（泛雅/慕课）平台作业题目与答案，支持导出为 TXT 和 DOCX 格式。

> ⚠️ **声明**: 本工具仅供个人学习与研究使用。请勿用于任何违反平台规定的行为。使用本工具产生的后果由使用者自行承担。

## 功能

- 根据作业 ID 自动爬取题目内容与正确答案
- 支持多作业批量爬取
- 支持数学公式显示（公式图片 → 文本）
- 导出为 TXT 文件（`version01.py`）
- 导出为 DOCX 文档并排版（`test01.py`）

## 文件说明

| 文件 | 说明 |
|------|------|
| `test01.py` | 完整版：批量爬取多作业，导出为 DOCX 文档（含字体排版、分页） |
| `version01.py` | 简化版：爬取单个作业，导出为 TXT 文件 |

## 使用前准备

### 1. 安装依赖

```bash
pip install requests beautifulsoup4 python-docx
```

### 2. 获取配置参数

1. 登录超星学习通网页版，进入作业页面
2. 打开浏览器开发者工具（F12）
3. 从网络请求中获取以下信息：
   - **Cookie**: 请求头中的完整 Cookie 字符串
   - **courseId / classId / cpi**: URL 中的课程相关参数
   - **workId / answerId / enc**: 作业相关参数

### 3. 配置脚本

#### test01.py

在 `if __name__ == "__main__":` 部分修改配置：

```python
COOKIE_STRING = "你的Cookie字符串"
BASE_URL = "https://mooc1.chaoxing.com/mooc-ans/mooc2/work/view?courseId=你的courseId&classId=你的classId&cpi=你的cpi"

assignment_list = [
    ['workId1', 'answerId1', 'enc1', '作业1 名称'],
    ['workId2', 'answerId2', 'enc2', '作业2 名称'],
]
```

#### version01.py

```python
TARGET_URL = "完整的作业URL（含所有参数）"
COOKIE_STRING = "你的Cookie字符串"
```

### 4. 运行

```bash
python test01.py
# 或
python version01.py
```

运行后将生成 `所有作业题目.docx` + `所有作业答案.docx`（test01.py）或 `questions.txt` + `answers.txt`（version01.py）。

## 注意事项

- Cookie 有有效期，过期后需要重新获取
- 部分数学公式可能以图片形式存在，脚本会尝试提取公式文本
- 如遇反爬机制，可适当增加请求延迟
