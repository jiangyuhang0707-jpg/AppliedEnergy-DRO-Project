# GitHub 上传操作步骤（中文）

> 本版本已按 GitHub 用户名 `jiangyuhang0707-jpg` 修改仓库地址。正式上传前，请确认你的 GitHub 个人主页是否为 `https://github.com/jiangyuhang0707-jpg`。如果实际用户名不同，需要同步修改论文和仓库包中的 URL。

## 1. 创建 GitHub 仓库

1. 登录 GitHub。
2. 右上角点击 `+`。
3. 选择 `New repository`。
4. Repository name 填：`AppliedEnergy-DRO-Project`。
5. Visibility 选择 `Public`。
6. 不要勾选自动创建 README、LICENSE 或 .gitignore，因为本包已经包含这些文件。
7. 点击 `Create repository`。

## 2. 在电脑上解压本包

将 `AppliedEnergy-DRO-Project_GitHubReady_jiangyuhang0707-jpg.zip` 解压，得到文件夹：

```text
AppliedEnergy-DRO-Project
```

进入这个文件夹，确认能看到：`README.md`、`main.tex`、`data/`、`scripts/`、`figures/`。

## 3. 安装 Git

如果电脑还没有安装 Git，先安装 Git for Windows。安装后，右键项目文件夹，选择 `Open Git Bash here`。

## 4. 上传到 GitHub

在 Git Bash 中运行：

```bash
git init
git add .
git commit -m "Initial release of Applied Energy DRO replication package"
git branch -M main
git remote add origin https://github.com/jiangyuhang0707-jpg/AppliedEnergy-DRO-Project.git
git push -u origin main
```

如果 GitHub 要求登录，按提示使用浏览器授权或输入 Personal Access Token。

## 5. 上传后检查

打开：

```text
https://github.com/jiangyuhang0707-jpg/AppliedEnergy-DRO-Project
```

确认：

1. 仓库是 Public。
2. 首页可以直接看到 README。
3. `data/`、`scripts/`、`figures/` 都存在。
4. `main.pdf` 和 `supplementary_material.pdf` 能打开。
5. 没有 `FINAL_*_NOTES.md`、`*.log`、`*.aux` 等内部文件。

## 6. 创建 Release

1. GitHub 仓库页面点击右侧或上方的 `Releases`。
2. 点击 `Create a new release`。
3. Tag 填：`v1.0-submission`。
4. Title 填：`Initial submission replication package`。
5. 点击 `Publish release`。

投稿前，论文中的 GitHub 地址应与仓库地址一致。
