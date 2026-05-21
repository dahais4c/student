"""
自动化脚本：初始化本地 Git 仓库并推送到 GitHub
支持 GitHub CLI (gh) 或 Git + Personal Access Token 两种方式创建远程仓库
"""

import subprocess
import sys
import os
import platform


def run_cmd(cmd, check=True, capture=True, input_text=None):
    """执行系统命令并返回结果"""
    print(f"  > {' '.join(cmd)}")
    try:
        result = subprocess.run(
            cmd,
            check=check,
            capture_output=capture,
            text=True,
            input=input_text,
            shell=(platform.system() == "Windows"),
        )
        return result
    except subprocess.CalledProcessError as e:
        return e


def print_step(msg):
    print(f"\n{'=' * 50}")
    print(f"  {msg}")
    print(f"{'=' * 50}")


def print_ok(msg):
    print(f"  [OK] {msg}")


def print_err(msg):
    print(f"  [ERROR] {msg}")


def print_warn(msg):
    print(f"  [WARN] {msg}")


# ──────────────────────────── Step 1: 检查 Git ────────────────────────────
def check_git():
    print_step("Step 1/7: 检查 Git 是否已安装")
    result = run_cmd(["git", "--version"], check=False)
    if result.returncode != 0:
        print_err("未检测到 Git！请先安装 Git：")
        print("    https://git-scm.com/downloads")
        if platform.system() == "Windows":
            print("    或在 PowerShell 中执行: winget install Git.Git")
        elif platform.system() == "Darwin":
            print("    或执行: brew install git")
        sys.exit(1)
    git_version = result.stdout.strip()
    print_ok(f"Git 已安装: {git_version}")
    return True


# ──────────────────────────── Step 2: 检查 GitHub CLI ─────────────────────
def check_gh():
    print_step("Step 2/7: 检查 GitHub CLI (gh) 是否已安装")
    result = run_cmd(["gh", "--version"], check=False)
    if result.returncode != 0:
        print_warn("未检测到 GitHub CLI (gh)")
        print("    推荐安装 GitHub CLI 以获得最佳体验：")
        print("    https://cli.github.com/")
        if platform.system() == "Windows":
            print("    或执行: winget install GitHub.cli")
        elif platform.system() == "Darwin":
            print("    或执行: brew install gh")
        print("    将回退到 Git 命令 + Personal Access Token 方式")
        return False

    gh_version = result.stdout.strip().splitlines()[0]
    print_ok(f"GitHub CLI 已安装: {gh_version}")

    # 检查是否已登录
    auth_result = run_cmd(["gh", "auth", "status"], check=False)
    if auth_result.returncode != 0:
        print_err("GitHub CLI 未登录！请先执行以下命令登录：")
        print("    gh auth login")
        print("    推荐使用浏览器登录: gh auth login --web")
        sys.exit(1)

    print_ok("GitHub CLI 已登录")
    return True


# ──────────────────────────── Step 3: 初始化 Git 仓库 ─────────────────────
def init_git_repo(project_dir):
    print_step("Step 3/7: 初始化本地 Git 仓库")

    if os.path.exists(os.path.join(project_dir, ".git")):
        print_warn("本地 Git 仓库已存在，跳过初始化")
        return

    result = run_cmd(["git", "init"], check=False)
    if result.returncode != 0:
        print_err(f"Git 初始化失败: {result.stderr.strip()}")
        sys.exit(1)
    print_ok("Git 仓库初始化成功")


# ──────────────────────────── Step 4: 创建 .gitignore ─────────────────────
def create_gitignore(project_dir):
    print_step("Step 4/7: 创建 .gitignore 文件")

    gitignore_path = os.path.join(project_dir, ".gitignore")

    gitignore_content = """\
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
*.egg-info/
dist/
build/
*.egg
.eggs/
*.whl
.venv/
venv/
env/

# Node.js
node_modules/
npm-debug.log*
yarn-debug.log*
yarn-error.log*
.pnpm-store/

# 环境变量
.env
.env.*
!.env.example

# IDE / 编辑器
.vscode/
.idea/
*.swp
*.swo
*~
*.sublime-project
*.sublime-workspace

# OS 生成的文件
.DS_Store
Thumbs.db
Desktop.ini
ehthumbs.db

# Git
.git/

# 数据与导出 (根据需要调整)
# students_data.json
# students_export.csv

# 日志
*.log

# 测试与覆盖率
htmlcov/
.coverage
.coverage.*
coverage/
.pytest_cache/
.mypy_cache/
"""

    if os.path.exists(gitignore_path):
        print_warn(".gitignore 文件已存在，将覆盖")

    with open(gitignore_path, "w", encoding="utf-8") as f:
        f.write(gitignore_content)
    print_ok(f".gitignore 已创建: {gitignore_path}")


# ──────────────────────────── Step 5: 提交代码 ────────────────────────────
def commit_code(project_dir):
    print_step("Step 5/7: 添加文件并提交")

    # 添加所有文件到暂存区
    add_result = run_cmd(["git", "add", "-A"], check=False)
    if add_result.returncode != 0:
        print_err(f"添加文件失败: {add_result.stderr.strip()}")
        sys.exit(1)
    print_ok("文件已添加到暂存区")

    # 检查是否有待提交的文件
    status_result = run_cmd(["git", "status", "--porcelain"], check=False)
    if status_result.returncode != 0:
        print_err("检查暂存区状态失败")
        sys.exit(1)

    if not status_result.stdout.strip():
        print_warn("没有需要提交的文件变更，跳过提交")
        return

    # 显示待提交的文件
    files = [line.strip() for line in status_result.stdout.strip().splitlines()]
    print(f"  待提交文件 ({len(files)} 个):")
    for f in files:
        print(f"    {f}")

    # 提交
    commit_msg = "Initial commit"
    commit_result = run_cmd(
        ["git", "commit", "-m", commit_msg], check=False
    )
    if commit_result.returncode != 0:
        print_err(f"提交失败: {commit_result.stderr.strip()}")
        sys.exit(1)
    print_ok(f"代码已提交: {commit_msg}")


# ──────────────────────────── Step 6: 重命名分支为 main ───────────────────
def rename_branch():
    print_step("Step 6/7: 将本地分支重命名为 main")

    # 获取当前分支名
    branch_result = run_cmd(["git", "branch", "--show-current"], check=False)
    if branch_result.returncode != 0:
        print_err("获取当前分支名失败")
        sys.exit(1)

    current_branch = branch_result.stdout.strip()
    print(f"  当前分支: {current_branch}")

    if current_branch == "main":
        print_ok("当前分支已是 main，无需重命名")
        return

    # 如果 main 分支已存在，先删除
    check_main = run_cmd(["git", "show-ref", "--verify", "refs/heads/main"], check=False)
    if check_main.returncode == 0:
        print_warn("本地 main 分支已存在，将强制重命名当前分支为 main")
        run_cmd(["git", "branch", "-D", "main"], check=False)

    rename_result = run_cmd(["git", "branch", "-M", "main"], check=False)
    if rename_result.returncode != 0:
        print_err(f"重命名分支失败: {rename_result.stderr.strip()}")
        sys.exit(1)
    print_ok("分支已重命名为 main")


# ──────────────────────────── Step 7: 创建远程仓库并推送 ──────────────────
def push_to_github_via_gh(repo_name, is_private):
    """使用 GitHub CLI 创建远程仓库并推送"""
    print_step("Step 7/7: 通过 GitHub CLI 创建远程仓库并推送")

    visibility = "--private" if is_private else "--public"

    # 检查远程仓库是否已存在
    user_result = run_cmd(["gh", "repo", "view", repo_name], check=False)
    if user_result.returncode == 0:
        print_err(f"远程仓库 '{repo_name}' 已存在！")
        print("    请选择其他仓库名或手动删除已有仓库：")
        print(f"    gh repo delete {repo_name}")
        sys.exit(1)

    # 创建远程仓库
    create_result = run_cmd(
        ["gh", "repo", "create", repo_name, visibility, "--source=.", "--push"],
        check=False,
    )

    if create_result.returncode != 0:
        print_err(f"创建远程仓库失败: {create_result.stderr.strip()}")
        sys.exit(1)

    print_ok(f"远程仓库创建成功！")
    print_ok(f"仓库地址: https://github.com/{repo_name}")


def push_to_github_via_git(repo_name, token, is_private):
    """使用 Git 命令 + Token 创建远程仓库并推送"""
    print_step("Step 7/7: 通过 Git + Token 创建远程仓库并推送")

    # 获取 GitHub 用户名
    api_result = run_cmd(
        [
            "curl", "-s", "-H",
            f"Authorization: token {token}",
            "https://api.github.com/user",
        ],
        check=False,
    )
    if api_result.returncode != 0 or not api_result.stdout.strip():
        print_err("无法连接 GitHub API，请检查 Token 和网络")
        sys.exit(1)

    import json
    try:
        user_info = json.loads(api_result.stdout)
        username = user_info.get("login")
        if not username:
            print_err("Token 无效或已过期，请检查 Personal Access Token")
            sys.exit(1)
    except json.JSONDecodeError:
        print_err("GitHub API 返回数据格式异常")
        sys.exit(1)

    print_ok(f"已确认 GitHub 用户: {username}")

    # 检查远程仓库是否已存在
    check_result = run_cmd(
        [
            "curl", "-s", "-o", "/dev/null", "-w", "%{http_code}",
            "-H", f"Authorization: token {token}",
            f"https://api.github.com/repos/{username}/{repo_name}",
        ],
        check=False,
    )
    if check_result.stdout.strip() == "200":
        print_err(f"远程仓库 '{username}/{repo_name}' 已存在！")
        print("    请更换仓库名或到 GitHub 手动删除")
        sys.exit(1)

    # 通过 API 创建远程仓库
    private_flag = "true" if is_private else "false"
    create_payload = json.dumps({
        "name": repo_name,
        "private": bool(is_private),
        "auto_init": False,
    })

    create_result = run_cmd(
        [
            "curl", "-s", "-X", "POST",
            "-H", f"Authorization: token {token}",
            "-H", "Content-Type: application/json",
            "-d", create_payload,
            "https://api.github.com/user/repos",
        ],
        check=False,
    )

    if create_result.returncode != 0 or '"full_name"' not in create_result.stdout:
        print_err(f"创建远程仓库失败: {create_result.stderr.strip() or create_result.stdout.strip()}")
        sys.exit(1)

    print_ok(f"远程仓库创建成功")

    # 关联远程仓库
    remote_url = f"https://{token}@github.com/{username}/{repo_name}.git"
    remote_result = run_cmd(["git", "remote", "add", "origin", remote_url], check=False)
    if remote_result.returncode != 0:
        # 可能 origin 已存在，先删除再添加
        run_cmd(["git", "remote", "remove", "origin"], check=False)
        remote_result = run_cmd(["git", "remote", "add", "origin", remote_url], check=False)
        if remote_result.returncode != 0:
            print_err("关联远程仓库失败")
            sys.exit(1)
    print_ok("远程仓库已关联 (origin)")

    # 推送
    push_result = run_cmd(["git", "push", "-u", "origin", "main", "--force"], check=False)
    if push_result.returncode != 0:
        print_err(f"推送失败: {push_result.stderr.strip()}")
        print("    可能原因: Token 权限不足或网络问题")
        sys.exit(1)

    print_ok(f"代码已推送到: https://github.com/{username}/{repo_name}")

    # 将远程 URL 改为不含 Token 的形式（安全）
    run_cmd(
        ["git", "remote", "set-url", "origin", f"https://github.com/{username}/{repo_name}.git"],
        check=False,
    )
    print_ok("已清除远程 URL 中的 Token（安全措施）")


# ──────────────────────────── 主流程 ──────────────────────────────────────
def main():
    print(r"""
╔══════════════════════════════════════════════════════╗
║       Git 仓库初始化 & GitHub 自动推送工具           ║
╚══════════════════════════════════════════════════════╝
    """)

    project_dir = os.getcwd()
    print(f"  项目目录: {project_dir}")
    print(f"  操作系统: {platform.system()} {platform.release()}")

    # ── 交互输入 ──
    print()
    repo_name = input("  请输入 GitHub 仓库名称 (默认: student): ").strip()
    if not repo_name:
        repo_name = "student"

    # 校验仓库名格式
    if not all(c.isalnum() or c in "-._" for c in repo_name):
        print_err("仓库名只能包含字母、数字、连字符(-)、下划线(_) 和点(.)")
        sys.exit(1)

    private_input = input("  是否创建私有仓库？(Y/n): ").strip().lower()
    is_private = private_input != "n"

    print(f"\n  仓库名: {repo_name}")
    print(f"  可见性: {'私有 (Private)' if is_private else '公开 (Public)'}")
    confirm = input("  确认继续？(Y/n): ").strip().lower()
    if confirm == "n":
        print("  已取消操作")
        sys.exit(0)

    # ── Step 1: 检查 Git ──
    check_git()

    # ── Step 2: 检查 GitHub CLI ──
    has_gh = check_gh()

    # ── Step 3: 初始化仓库 ──
    init_git_repo(project_dir)

    # ── Step 4: 创建 .gitignore ──
    create_gitignore(project_dir)

    # ── Step 5: 提交代码 ──
    commit_code(project_dir)

    # ── Step 6: 重命名分支 ──
    rename_branch()

    # ── Step 7: 创建远程仓库并推送 ──
    if has_gh:
        push_to_github_via_gh(repo_name, is_private)
    else:
        print("\n  由于未安装 GitHub CLI，需要使用 Personal Access Token。")
        print("  请前往 https://github.com/settings/tokens 创建 Token")
        print("  所需权限: repo (完整仓库访问权限)")
        print()
        token = input("  请输入 Personal Access Token: ").strip()
        if not token:
            print_err("Token 不能为空")
            sys.exit(1)
        push_to_github_via_git(repo_name, token, is_private)

    # ── 完成 ──
    print(f"""
{'=' * 50}
  全部完成！
{'=' * 50}
  仓库已成功推送到 GitHub。
  后续更新代码时，执行:
    git add -A
    git commit -m "your message"
    git push
{'=' * 50}
    """)


if __name__ == "__main__":
    main()
