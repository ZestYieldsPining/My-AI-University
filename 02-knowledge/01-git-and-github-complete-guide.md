# 第 1 课：大一新生的 Git 与 GitHub 完全实战讲义

> **为什么大一就要用 Git？**  
> 你一定见过这种文件夹：`课程设计_v1.zip`、`课程设计_最终版.zip`、`课程设计_最终不改了_真最后一版.zip`。一旦改坏了代码，想退回昨天下午能跑通的版本，只能靠回忆重写。  
> **Git 就是代码世界的“游戏存档器”**；而 **GitHub 就是“云端存档服务器 + 工程师的简历展示橱窗”**。

---

## 1. 先分清：Git 和 GitHub 不是同一个东西！

| 对比项 | **Git** | **GitHub** |
| :--- | :--- | :--- |
| **是什么** | 装在你笔记本电脑里的**本地软件** | 微软旗下的**云端代码托管网站** |
| **断网能用吗** | ✅ 可以！照样存档、看历史、切分支 | ❌ 联网才能把本地存档上传或下载 |
| **比喻** | 单机游戏里的本地存档功能 | 游戏的云存档平台 + 玩家社区 |

---

## 2. Git 最核心的“四个区域”模型（看懂这张图就通了 80%）

几乎所有大一新生用 Git 犯迷糊，都是因为搞不清为什么要先 `git add` 再 `git commit`，然后还要 `git push`。看下面这张流水线图：

```text
  [1. 工作区 Working Tree]       你用 Typora / 编辑器正在修改的文件
             |
             |  git add <文件> （或 git add .）   <-- 挑选要打包进快递盒的文件
             v
  [2. 暂存区 Staging Area]         快递打包台（决定这次存档要包含哪些改动）
             |
             |  git commit -m "说明"             <-- 封箱贴标签，生成一个不可篡改的永久存档
             v
  [3. 本地仓库 Local Repo]         你电脑硬盘里 .git/ 目录下的全部历史存档
             |
             |  git push                         <-- 把新存档寄到云端备份
             v
  [4. 远程仓库 GitHub (origin)]    GitHub 服务器上的仓库（git pull 则是把云端新存档拉回本地）
```

### 为什么要多一个“暂存区（`git add`）”？
假设你今天改了 3 个文件：A 是修复了一个 Bug，B 是新写了一半的草稿，C 是临时测试文件。你只想把修复 Bug 的 A 先存一个干净的档，不想把写了一半的 B 混进去——这时你就可以只 `git add A`，然后 `git commit`，完美把一次改动拆成逻辑清晰的记录！

---

## 3. 日常 95% 场景只用这 8 条命令

以下所有命令都在 **Windows PowerShell 且位于 `d:\My-aiiuniversity` 目录下**执行：

### ① 每天开工前先看一眼：`git status`
```powershell
git status
```
- **作用**：查看当前哪些文件被修改了（红色：还没放进暂存区）、哪些准备好了（绿色：已 `add` 等待 `commit`）、或者是不是 `nothing to commit, working tree clean`（全部已存档，干净）。
- 也可以用精简版：`git status -sb`（同时显示你是否 `ahead 1`——有 1 个本地存档还没 `push` 到 GitHub）。

### ② 提交前自查改动：`git diff`
```powershell
git diff
```
- **作用**：逐行对比你改了什么（`-` 红色代表删掉的行，`+` 绿色代表新增的行）。**提交前扫一眼 `git diff`，能防止把临时调试的 `print("111")` 或密钥误提交！**

### ③ 放进暂存区：`git add`
```powershell
git add 00-console/daily-tasks.md   # 只放指定文件
git add .                           # 把当前目录所有改动（除 .gitignore 外）全部放入暂存区
```

### ④ 生成永久本地存档：`git commit`
```powershell
git commit -m "docs(english): add daily vocabulary log"
```
- **大厂规范格式（Conventional Commits）**：`<类型>(范围): 干了什么`
  - `feat:` 新增功能、`fix:` 修复 Bug、`docs:` 改文档/笔记、`test:` 写测试、`chore:` 改配置。
  - **绝对不要写** `git commit -m "111"` 或 `"update"`，半年后你自己都看不懂当时改了啥。

### ⑤ 查看历史存档记录：`git log`
```powershell
git log --oneline -n 5
```
- 查看最近 5 次提交的唯一编号（哈希前 7 位，如 `d3940a8`）和标题。

### ⑥ 上传到 GitHub / 从 GitHub 同步：`git push` & `git pull`
```powershell
git push   # 把本地已 commit 的新存档推到 GitHub
git pull   # 如果你在另一台电脑或网页上改了文件，拉取到本地合并
```

### ⑦ 悔棋救命命令（大一必会！）
- **手滑 `git add .` 把不该加的文件放进暂存区了（还没 `commit`）**：
  ```powershell
  git restore --staged <文件路径>   # 只把它撤出打包台，你写的代码内容不会丢！
  ```
- **把某个文件改乱了，想彻底丢弃未提交的修改，恢复到上次存档的样子**（⚠️ 危险操作，不可逆）：
  ```powershell
  git restore <文件路径>
  ```

---

## 4. `.gitignore`：保护隐私与保持仓库清爽的门神

项目根目录下的 [.gitignore](../.gitignore) 告诉 Git：“**名单里的文件永远假装看不见，就算敲 `git add .` 也别带上它们！**”

看看我们项目里的几条关键规则：
```gitignore
.env            # 放真实 API Key 的文件，绝不上传
.env.*
!.env.example   # 感叹号 ! 是“例外放行”：安全模板文件允许上传给别人看格式
.venv/          # 虚拟环境动辄几百 MB，换台电脑用 requirements-dev.txt 重装即可，不传仓库
*.log           # 本地运行日志，只留给自己看
logs/
```

> **重要常识**：`.gitignore` 只对“**尚未被 Git 跟踪的新文件**”生效。如果一个文件之前已经被你 `commit` 进历史了，后来再把它写进 `.gitignore` 是删不掉历史记录的！所以每次建新项目，**第一步永远是先写好 `.gitignore`**。

---

## 5. 分支（Branch）是什么？什么时候用？

目前你都在主干道 `main` 上直接提交，一个人用完全够了。  
未来当你准备给 `07-platform` 做一个大改动（比如接入 RAG 数据库，可能要改 3 天、中间代码一直报错），就可以开一条平行宇宙分支：
```powershell
git switch -c feat/rag-search   # 切出一条新分支开发，main 分支永远保持可运行！
# ... 开发并多次 commit ...
git switch main                 # 回到主分支
git merge feat/rag-search       # 确认没问题后合并回 main
```

---

## 本课自测（点击展开核对答案）

<details>
<summary>自测题 1：你修改了 `daily-tasks.md`，直接运行 `git push` 却提示 `Everything up-to-date`，GitHub 上根本没更新，为什么？</summary>

**答案与解析**：  
`git push` 只会上传“已经通过 `git add` + `git commit` 形成本地存档”的记录！你只修改了工作区文件却没有打包提交，所以云端和本地仓库最后一次存档还是一样的。正确顺序是：`git add .` → `git commit -m "..."` → `git push`。
</details>

<details>
<summary>自测题 2：如果手滑把一个包含真实密码的文件放进了暂存区（执行了 `git add .` 但还没 `commit`），怎么安全撤回，且不把文件本身删掉？</summary>

**答案与解析**：  
执行 `git restore --staged <文件名>`。它会把文件从暂存区（打包台）撤回工作区，文件内容原封不动保留；之后记得把该文件名加入 `.gitignore` 并用 `git status` 确认它不再出现。
</details>

<details>
<summary>自测题 3：为什么 `.env` 必须加入 `.gitignore`，而 `.env.example` 却要用 `!.env.example` 放行上传？</summary>

**答案与解析**：  
`.env` 里存放着你私人的真实 API Key 或密码，上传到 GitHub 会有严重泄漏风险；而 `.env.example` 只写变量名和占位符说明（不含任何真实密钥），上传它可以让未来的你（或团队成员）知道需要配置哪些环境变量。
</details>
