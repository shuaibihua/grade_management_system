# 使用文档：基于 Flask 的成绩管理系统

## 1. 启动系统

1. 确认电脑已安装 Python 3.10 或更高版本。
2. 进入项目目录 `grade_management_system`。
3. Windows 运行 `start.bat` 或 `.\start.ps1`；macOS/Linux 运行 `./start.sh`。
4. 浏览器打开 `http://127.0.0.1:5000`。
5. 使用默认账号登录：`admin / admin123`。

首次启动会自动创建 SQLite 数据库并写入演示数据。

如果提示没有 `pip`，表示这台电脑的 Python 安装不完整或虚拟环境中没有 pip，脚本无法安装 Flask。建议重新安装官网 Python 3.10 或更高版本，并勾选 `pip` 和 `Add python.exe to PATH`。也可以先尝试在终端执行 `python -m ensurepip --upgrade` 后重新运行启动脚本。

### PyCharm 启动

在 PyCharm 中应打开整个 `grade_management_system` 文件夹，而不是只打开某个 `.py` 文件。运行配置请选择项目根目录下的 `run.py`：

- Script path：`<项目目录>\run.py`
- Working directory：`<项目目录>`
- Python interpreter：`<项目目录>\.venv\Scripts\python.exe`

不要直接运行 `app\routes.py`。该文件是 Flask 包内部模块，直接运行会触发 `ImportError: attempted relative import with no known parent package`。

## 2. 学生管理

- 点击顶部导航的“学生”进入学生列表。
- 点击“新增学生”录入学号、姓名、性别、专业、班级、入学年份和电话。
- 使用搜索框可按学号、姓名、专业或班级查询。
- 点击“编辑”可修改学生信息。
- 点击“删除”会删除该学生及其关联成绩，请谨慎操作。

## 3. 课程管理

- 点击顶部导航的“课程”进入课程列表。
- 点击“新增课程”录入课程编号、课程名称、学分和任课教师。
- 课程编号不能重复。
- 删除课程时会同步删除该课程下的成绩记录。

## 4. 成绩管理

- 点击顶部导航的“成绩”进入成绩列表。
- 点击“新增成绩”，选择学生、课程和学期，输入平时成绩与考试成绩。
- 系统自动计算总评成绩：`总评 = 平时成绩 × 40% + 考试成绩 × 60%`。
- 同一学生、同一课程、同一学期只能保存一条成绩。
- 支持按关键词、课程和学期筛选。
- 点击“导出 CSV”可导出当前筛选结果。

## 5. 首页统计

首页展示：

- 学生数、课程数、成绩记录数和总体平均分。
- 每门课程的成绩人数、平均分、最高分、最低分和及格率。
- 最近更新的成绩记录。

首页的“恢复演示数据”会清空当前数据库并重新写入演示数据，仅建议在演示或测试时使用。

## 6. 数据迁移

系统数据保存在 `instance/grades.sqlite3`。迁移步骤：

1. 复制整个 `grade_management_system` 目录到新电脑。
2. 如果要保留已有数据，确认 `instance/grades.sqlite3` 一并复制。
3. 在新电脑运行 `start.bat`、`start.ps1` 或 `start.sh`。

如果删除 `instance/grades.sqlite3`，系统下次启动会重新生成演示数据。
