# 基于 Flask 的成绩管理系统

这是《Python及其工程应用》期末大作业的 Web 应用选题实现。系统使用 Flask、SQLite 和原生 HTML/CSS 构建，适合课程设计演示、局域网单机部署和后续扩展。

## 功能

- 管理员登录：默认账号 `admin`，默认密码 `admin123`。
- 学生管理：新增、查询、编辑、删除学生信息。
- 课程管理：新增、查询、编辑、删除课程信息。
- 成绩管理：按学生、课程、学期录入平时成绩和考试成绩。
- 自动计算：总评成绩 = 平时成绩 * 40% + 考试成绩 * 60%。
- 统计分析：首页展示课程平均分、最高分、最低分、及格率。
- 数据导出：按当前筛选条件导出 CSV，兼容 Excel 中文显示。
- 演示数据：首次启动自动生成示例学生、课程和成绩。

## 快速启动

Windows：

```powershell
cd grade_management_system
.\start.ps1
```

也可以双击 `start.bat`。

macOS / Linux：

```bash
cd grade_management_system
chmod +x start.sh
./start.sh
```

浏览器访问：

```text
http://127.0.0.1:5000
```

如果启动脚本提示没有 `pip`，说明当前 Python 安装不完整，无法安装 Flask 依赖。优先重新安装官网 Python 3.10+，安装时勾选 `pip` 和 `Add python.exe to PATH`；也可以先尝试执行：

```powershell
python -m ensurepip --upgrade
python -m pip install --upgrade pip
```

## PyCharm 启动方式

不要直接运行 `app/routes.py`、`app/models.py` 等内部模块，否则会出现：

```text
ImportError: attempted relative import with no known parent package
```

正确方式是在 PyCharm 中打开整个 `grade_management_system` 文件夹，然后运行项目根目录下的 `run.py`。

推荐配置：

```text
Script path: <项目目录>\run.py
Working directory: <项目目录>
Python interpreter: <项目目录>\.venv\Scripts\python.exe
```

如果只是想快速启动，也可以在 PyCharm 的 Terminal 里执行：

```powershell
.\start.ps1
```

## 手动启动

```powershell
cd grade_management_system
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run.py
```

## 配置

可通过环境变量调整运行参数：

```text
HOST=127.0.0.1
PORT=5000
SECRET_KEY=please-change-me
ADMIN_USERNAME=admin
ADMIN_PASSWORD=admin123
GRADE_DB=instance/grades.sqlite3
```

数据库文件默认位于 `instance/grades.sqlite3`。迁移到其他电脑时，复制整个项目目录即可；如需保留已有数据，同时复制 `instance` 目录。

## 测试

安装依赖后运行：

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests
```

## 发布到 GitHub / Gitee

```bash
git init
git add .
git commit -m "基于 Flask 的成绩管理系统"
git branch -M main
git remote add origin <你的仓库地址>
git push -u origin main
```
