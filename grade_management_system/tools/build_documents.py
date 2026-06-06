from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[1]
DOCS_DIR = ROOT / "docs"
REPORT_PATH = DOCS_DIR / "实验报告_基于Flask的成绩管理系统.docx"
USAGE_DOCX_PATH = DOCS_DIR / "使用文档_基于Flask的成绩管理系统.docx"


def set_east_asia_font(run, font_name):
    run.font.name = font_name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), font_name)


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_text(cell, text, bold=False, fill=None):
    cell.text = ""
    paragraph = cell.paragraphs[0]
    paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = paragraph.add_run(str(text))
    set_east_asia_font(run, "宋体")
    run.font.size = Pt(10.5)
    run.bold = bold
    if fill:
        set_cell_shading(cell, fill)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


def set_table_widths(table, widths):
    table.autofit = False
    for row in table.rows:
        for idx, width in enumerate(widths):
            cell = row.cells[idx]
            cell.width = width
            tc_pr = cell._tc.get_or_add_tcPr()
            tc_w = tc_pr.find(qn("w:tcW"))
            if tc_w is None:
                tc_w = OxmlElement("w:tcW")
                tc_pr.append(tc_w)
            tc_w.set(qn("w:w"), str(int(width.inches * 1440)))
            tc_w.set(qn("w:type"), "dxa")


def add_table(doc, headers, rows, widths):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    set_table_widths(table, widths)
    for i, header in enumerate(headers):
        set_cell_text(table.rows[0].cells[i], header, bold=True, fill="E8EEF5")
    for row_data in rows:
        cells = table.add_row().cells
        for i, value in enumerate(row_data):
            set_cell_text(cells[i], value)
    doc.add_paragraph()
    return table


def configure_document(doc, title_text):
    section = doc.sections[0]
    section.page_width = Inches(8.27)
    section.page_height = Inches(11.69)
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)

    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "宋体"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    normal.font.size = Pt(12)
    normal.paragraph_format.line_spacing = 1.25
    normal.paragraph_format.space_after = Pt(6)

    for style_name, size, color in [
        ("Heading 1", 16, "2E74B5"),
        ("Heading 2", 14, "2E74B5"),
        ("Heading 3", 12, "1F4D78"),
    ]:
        style = styles[style_name]
        style.font.name = "黑体"
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "黑体")
        style.font.size = Pt(size)
        style.font.color.rgb = RGBColor.from_string(color)
        style.paragraph_format.space_before = Pt(12)
        style.paragraph_format.space_after = Pt(6)
        style.paragraph_format.line_spacing = 1.25

    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = footer.add_run(title_text)
    set_east_asia_font(run, "宋体")
    run.font.size = Pt(9)
    run.font.color.rgb = RGBColor(100, 110, 125)


def paragraph(doc, text="", bold=False, align=None):
    p = doc.add_paragraph()
    if align is not None:
        p.alignment = align
    run = p.add_run(text)
    set_east_asia_font(run, "宋体")
    run.font.size = Pt(12)
    run.bold = bold
    p.paragraph_format.line_spacing = 1.25
    p.paragraph_format.space_after = Pt(6)
    return p


def heading(doc, text, level=1):
    return doc.add_heading(text, level=level)


def add_cover(doc, title, subtitle):
    for _ in range(2):
        paragraph(doc)
    p = paragraph(doc, "《Python及其工程应用》课程报告", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
    p.runs[0].font.size = Pt(18)
    for _ in range(2):
        paragraph(doc)
    p = paragraph(doc, f"题目：{title}", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
    p.runs[0].font.size = Pt(16)
    paragraph(doc)
    fields = [
        ("学  院", "电子信息工程学院"),
        ("专  业", "________________"),
        ("学  号", "________________"),
        ("姓  名", "________________"),
        ("日  期", "2026年5月31日"),
    ]
    table = doc.add_table(rows=len(fields), cols=2)
    table.alignment = 1
    table.autofit = False
    set_table_widths(table, [Inches(1.4), Inches(3.5)])
    for row, (label, value) in zip(table.rows, fields):
        set_cell_text(row.cells[0], label, bold=True)
        set_cell_text(row.cells[1], value)
    for _ in range(6):
        paragraph(doc)
    paragraph(doc, "安徽大学电子信息工程学院", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
    paragraph(doc, subtitle, align=WD_ALIGN_PARAGRAPH.CENTER)
    doc.add_page_break()


def build_report():
    doc = Document()
    configure_document(doc, "基于 Flask 的成绩管理系统设计")
    add_cover(doc, "基于 Flask 的成绩管理系统设计", "期末课程设计报告")

    heading(doc, "一、选题及需求分析", 1)
    paragraph(
        doc,
        "本项目选择课程设计第一个选题“Web应用”，实现一个基于 Flask 的成绩管理系统。"
        "系统面向课程管理员或教师，解决学生信息、课程信息、成绩录入、成绩统计和结果导出的集中管理问题。",
    )
    add_table(
        doc,
        ["需求类别", "功能要求", "实现说明"],
        [
            ("学生管理", "新增、查询、编辑、删除学生信息", "学号唯一，删除学生时级联删除关联成绩"),
            ("课程管理", "维护课程编号、课程名称、学分和任课教师", "课程编号唯一，支持按编号、名称或教师搜索"),
            ("成绩管理", "按学生、课程、学期录入平时成绩和考试成绩", "同一学生、课程、学期只能有一条成绩记录"),
            ("成绩计算", "自动生成总评成绩和等级", "总评 = 平时成绩 × 40% + 考试成绩 × 60%"),
            ("统计导出", "展示课程统计并导出 CSV", "统计平均分、最高分、最低分、及格率，CSV 兼容 Excel"),
            ("可迁移性", "陌生计算机上少步骤启动", "提供 requirements.txt、start.bat、start.ps1、start.sh 和自动初始化数据库"),
        ],
        [Inches(1.35), Inches(2.25), Inches(2.4)],
    )

    heading(doc, "二、系统总体框架与理论", 1)
    paragraph(
        doc,
        "系统采用轻量级 MVC 思路组织：Flask 路由层负责请求分发，模型层封装 SQLite 数据访问，模板层负责页面展示。"
        "应用工厂 create_app 统一初始化配置、数据库和蓝图，便于测试和迁移。",
    )
    add_table(
        doc,
        ["层次", "模块", "职责"],
        [
            ("表现层", "templates + static", "提供登录页、工作台、学生、课程和成绩页面"),
            ("控制层", "app/routes.py", "处理 HTTP 请求、表单校验反馈、页面跳转和 CSV 导出"),
            ("业务层", "app/models.py", "封装 CRUD、成绩计算、统计查询和输入校验"),
            ("数据层", "app/db.py + schema.sql", "管理 SQLite 连接、建表、演示数据初始化"),
            ("启动层", "run.py + start scripts", "提供本地开发运行入口和跨平台启动脚本"),
        ],
        [Inches(1.2), Inches(1.8), Inches(3.0)],
    )
    paragraph(
        doc,
        "SQLite 作为嵌入式数据库，不需要单独安装数据库服务，数据文件默认存放在 instance/grades.sqlite3。"
        "这降低了部署复杂度，符合课程项目在陌生计算机上快速启动的要求。",
    )

    heading(doc, "三、系统详细设计", 1)
    heading(doc, "3.1 项目结构", 2)
    add_table(
        doc,
        ["路径", "说明"],
        [
            ("run.py", "应用启动入口，读取 HOST、PORT、FLASK_DEBUG 等环境变量"),
            ("app/__init__.py", "Flask 应用工厂，完成配置、数据库和蓝图注册"),
            ("app/db.py", "SQLite 连接管理、数据库初始化和演示数据写入"),
            ("app/models.py", "学生、课程、成绩和统计相关的数据访问函数"),
            ("app/routes.py", "登录、页面路由、表单处理、CSV 导出"),
            ("app/templates", "Jinja2 HTML 模板"),
            ("app/static/style.css", "页面样式"),
            ("tests/test_app.py", "单元测试，覆盖登录、首页、学生新增、导出和校验"),
            ("README.md / USAGE.md", "项目说明和使用文档"),
        ],
        [Inches(2.0), Inches(4.0)],
    )

    heading(doc, "3.2 数据库设计", 2)
    add_table(
        doc,
        ["数据表", "关键字段", "设计说明"],
        [
            ("students", "id, student_no, name, gender, major, class_name", "student_no 设置唯一约束"),
            ("courses", "id, course_code, name, credit, teacher", "course_code 设置唯一约束"),
            ("scores", "student_id, course_id, term, usual_score, exam_score", "通过外键关联学生和课程，并对 student_id + course_id + term 设置唯一约束"),
        ],
        [Inches(1.3), Inches(2.6), Inches(2.1)],
    )

    heading(doc, "3.3 关键功能设计", 2)
    add_table(
        doc,
        ["功能", "核心路由", "实现要点"],
        [
            ("管理员登录", "/login, /logout", "使用 Flask session 保存登录状态，默认账号为 admin/admin123"),
            ("学生管理", "/students, /students/new, /students/<id>/edit", "表单提交后调用 models 层完成校验和数据库写入"),
            ("课程管理", "/courses", "支持搜索、编辑和删除，删除课程会级联删除成绩"),
            ("成绩管理", "/scores", "支持关键词、课程、学期筛选；自动计算总评和等级"),
            ("CSV 导出", "/export/scores.csv", "使用 csv.writer 输出 UTF-8 BOM，便于 Excel 识别中文"),
            ("演示数据", "/reset-demo", "可一键恢复课程演示数据，便于答辩展示"),
        ],
        [Inches(1.35), Inches(2.1), Inches(2.55)],
    )
    paragraph(
        doc,
        "成绩等级划分规则为：90 分及以上为优秀，80 到 89.9 为良好，70 到 79.9 为中等，60 到 69.9 为及格，60 分以下为不及格。"
    )

    heading(doc, "四、测试验证", 1)
    paragraph(
        doc,
        "项目使用 Python unittest 对核心 Web 流程进行自动化测试，并使用 compileall 检查 Python 文件语法。"
        "本地验证结果为 5 项单元测试全部通过，代码编译检查通过。",
    )
    add_table(
        doc,
        ["测试项", "验证方式", "结果"],
        [
            ("登录保护", "未登录访问首页应跳转到 /login", "通过"),
            ("首页展示", "登录后首页包含工作台和课程统计", "通过"),
            ("学生新增", "提交学生表单后列表出现新增学生", "通过"),
            ("CSV 导出", "访问导出接口，内容包含表头和课程记录", "通过"),
            ("成绩校验", "录入超过 100 分的成绩应返回错误提示", "通过"),
            ("语法检查", "python -m compileall app tests run.py", "通过"),
        ],
        [Inches(1.5), Inches(3.0), Inches(1.5)],
    )

    heading(doc, "五、总结", 1)
    paragraph(
        doc,
        "本项目完成了一个可运行、可迁移、可测试的 Flask 成绩管理系统。系统功能覆盖学生、课程、成绩、统计和导出，"
        "通过 SQLite 降低部署门槛，通过启动脚本减少陌生计算机上的配置步骤。后续可继续扩展用户权限、批量导入、图表分析和云端部署等功能。"
    )

    heading(doc, "六、参考文献", 1)
    refs = [
        "Flask Documentation. Pallets Projects. https://flask.palletsprojects.com/",
        "Python sqlite3 Library Documentation. Python Software Foundation. https://docs.python.org/3/library/sqlite3.html",
        "Jinja Documentation. Pallets Projects. https://jinja.palletsprojects.com/",
        "Python unittest Documentation. Python Software Foundation. https://docs.python.org/3/library/unittest.html",
    ]
    for idx, ref in enumerate(refs, 1):
        paragraph(doc, f"[{idx}] {ref}")

    heading(doc, "七、源码地址及相关说明", 1)
    paragraph(doc, f"本地源码目录：{ROOT}")
    paragraph(
        doc,
        "项目已包含 .gitignore、README.md、USAGE.md、启动脚本和测试用例，可直接初始化 Git 仓库后发布到 GitHub 或 Gitee。"
        "正式提交课程报告前，可将此处补充为个人 GitHub/Gitee 仓库地址。",
    )
    add_table(
        doc,
        ["项目运行信息", "内容"],
        [
            ("启动方式", "Windows 运行 start.bat 或 .\\start.ps1；macOS/Linux 运行 ./start.sh"),
            ("访问地址", "http://127.0.0.1:5000"),
            ("默认账号", "admin / admin123"),
            ("数据库", "instance/grades.sqlite3，首次启动自动创建"),
            ("测试命令", ".\\.venv\\Scripts\\python.exe -m unittest discover -s tests"),
        ],
        [Inches(1.7), Inches(4.3)],
    )

    doc.save(REPORT_PATH)


def build_usage_docx():
    doc = Document()
    configure_document(doc, "基于 Flask 的成绩管理系统使用文档")
    p = paragraph(doc, "基于 Flask 的成绩管理系统", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
    p.runs[0].font.size = Pt(20)
    p = paragraph(doc, "使用文档", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
    p.runs[0].font.size = Pt(16)
    paragraph(doc, "适用版本：课程设计交付版    日期：2026年5月31日", align=WD_ALIGN_PARAGRAPH.CENTER)
    doc.add_page_break()

    heading(doc, "一、快速启动", 1)
    add_table(
        doc,
        ["环境", "步骤"],
        [
            ("Windows", "进入 grade_management_system 目录，运行 start.bat 或 PowerShell 命令 .\\start.ps1"),
            ("macOS/Linux", "进入 grade_management_system 目录，执行 chmod +x start.sh 后运行 ./start.sh"),
            ("浏览器访问", "打开 http://127.0.0.1:5000"),
            ("默认账号", "用户名 admin，密码 admin123"),
        ],
        [Inches(1.5), Inches(4.5)],
    )
    paragraph(
        doc,
        "首次启动脚本会自动创建虚拟环境、安装 Flask 依赖，并在数据库不存在时自动创建演示数据。"
    )
    heading(doc, "1.1 PyCharm 启动配置", 2)
    paragraph(
        doc,
        "在 PyCharm 中应打开整个 grade_management_system 文件夹，而不是只打开或运行某个 .py 文件。"
        "不要直接运行 app\\routes.py，该文件是 Flask 包内部模块，直接运行会触发相对导入错误。"
    )
    add_table(
        doc,
        ["配置项", "正确内容"],
        [
            ("Script path", "<项目目录>\\run.py"),
            ("Working directory", "<项目目录>"),
            ("Python interpreter", "<项目目录>\\.venv\\Scripts\\python.exe"),
            ("启动后访问", "http://127.0.0.1:5000"),
        ],
        [Inches(1.8), Inches(4.2)],
    )

    heading(doc, "二、主要操作流程", 1)
    add_table(
        doc,
        ["模块", "操作说明"],
        [
            ("登录", "打开系统后输入默认账号；如需修改账号密码，可通过 ADMIN_USERNAME 和 ADMIN_PASSWORD 环境变量配置"),
            ("学生管理", "进入“学生”页面，可新增、搜索、编辑、删除学生；学号不能重复"),
            ("课程管理", "进入“课程”页面，可维护课程编号、名称、学分和教师；课程编号不能重复"),
            ("成绩管理", "进入“成绩”页面，选择学生、课程和学期，录入平时成绩、考试成绩；总评自动计算"),
            ("导出数据", "在成绩页面筛选后点击“导出 CSV”，系统会导出当前筛选结果"),
            ("恢复演示数据", "首页点击“恢复演示数据”会清空当前数据并重新写入演示数据"),
        ],
        [Inches(1.5), Inches(4.5)],
    )

    heading(doc, "三、数据迁移", 1)
    paragraph(
        doc,
        "系统使用 SQLite 数据库，默认文件为 instance/grades.sqlite3。迁移到其他计算机时，复制整个 grade_management_system 目录即可。"
        "如需保留已有数据，请同时复制 instance 目录；如果数据库文件不存在，系统会在下一次启动时自动创建演示数据。"
    )

    heading(doc, "四、常见问题", 1)
    add_table(
        doc,
        ["问题", "处理方法"],
        [
            ("提示找不到 Python", "安装 Python 3.10 或更高版本，并勾选 Add Python to PATH"),
            ("提示没有 pip", "说明 Python 安装不完整或虚拟环境缺少 pip。先执行 python -m ensurepip --upgrade；仍失败则重新安装官网 Python，并勾选 pip 和 Add python.exe to PATH"),
            ("PowerShell 不允许运行脚本", "执行 Set-ExecutionPolicy -Scope CurrentUser RemoteSigned 后重新运行"),
            ("端口 5000 被占用", "设置环境变量 PORT=其他端口，例如 5001，再启动系统"),
            ("忘记账号密码", "默认 admin/admin123；如设置过环境变量，请检查当前终端环境"),
            ("导出的 CSV 中文乱码", "系统已写入 UTF-8 BOM，建议用 Excel 直接打开或导入 UTF-8 编码"),
        ],
        [Inches(2.0), Inches(4.0)],
    )

    heading(doc, "五、目录说明", 1)
    add_table(
        doc,
        ["目录或文件", "作用"],
        [
            ("app", "Flask 应用源代码"),
            ("tests", "单元测试"),
            ("docs", "实验报告和使用文档"),
            ("requirements.txt", "项目依赖列表"),
            ("start.bat / start.ps1 / start.sh", "跨平台启动脚本"),
            ("README.md / USAGE.md", "Markdown 说明文档"),
        ],
        [Inches(2.2), Inches(3.8)],
    )

    doc.save(USAGE_DOCX_PATH)


if __name__ == "__main__":
    DOCS_DIR.mkdir(exist_ok=True)
    build_report()
    build_usage_docx()
    print(REPORT_PATH)
    print(USAGE_DOCX_PATH)
