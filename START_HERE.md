# START HERE — Kynorbit

## 本仓库是什么

这是 Kynorbit 的总控仓库，负责统一定义项目目标、技术范围、项目关系、实验计划、数据许可治理、质量门槛和 AI Agent 工作协议。它不是所有子项目的 Monorepo，也不是实际 3D 运行时。

## 初始化顺序

### 第 1 步：确认命名和 GitHub 空间

- 建议 GitHub 总控仓库名：`kynorbit-program`。
- 检查当前 GitHub 账号/组织是否能创建该仓库。
- 检查计划中的子仓库名是否可用。
- 名称未确认前，不要批量创建七个空仓库。

### 第 2 步：本地初始化

```bash
# 解压后进入 kynorbit-program 目录
python --version
python scripts/validate_program.py
python scripts/generate_dashboard.py
```

预期结果：验证脚本报告 PASS；仪表盘显示所有项目与实验仍处于 PLANNED / DEFERRED 或初始化状态。

### 第 3 步：创建总控仓库

在 GitHub 新建空仓库 `kynorbit-program`，建议：
- 默认分支：`main`
- 初始不要让 GitHub 自动生成 README、LICENSE 或 .gitignore（本包已经包含）。
- 第一阶段可设为 Private，待数据许可、密钥和项目发布策略稳定后再决定公开范围。

```bash
git init
git add .
git commit -m "chore: initialize Kynorbit program baseline"
git branch -M main
git remote add origin https://github.com/<OWNER>/kynorbit-program.git
git push -u origin main
```

将 `<OWNER>` 替换成真实 GitHub 用户名或组织名。不要把占位符原样提交。

### 第 4 步：登记真实仓库状态

- `PROJECT-REGISTRY.json` 是项目映射唯一入口。
- 专业仓库创建后，再填入 `repository_url`、默认分支、状态文件路径和真实 HEAD。
- 尚未创建的仓库必须保持 `repository_url: null` 与 `lifecycle: PLANNED`。
- 不要把仓库规划等同于仓库已存在。

### 第 5 步：启动实验而不是先开发通用引擎

首批实验定义见 `04-experiments/`。推荐顺序：
1. `R-001`：ETH3D 室内场景重建，建立几何与新视角质量基线。
2. `H-001`：AIST++ 舞蹈动作到可编辑数字人，建立动态人体基线。
3. `D-001`：KITTI-360 道路/鱼眼/点云融合，建立户外动态场景基线。
4. `C-001`：AI 驱动程序化街区生成，建立从语言到可运行 3D 场景的基线。

每次只启动一个实验；先做最小子集，核实下载体量、许可和硬件需求。

## 关键区别

- `PLANNED`：只表示已规划。
- `IMPLEMENTED`：有代码，不代表运行成功。
- `RUNTIME_VERIFIED`：在记录的环境中真实运行通过。
- `VISUAL_VERIFIED`：已检查实际渲染画面。
- `ACCEPTED`：达到该实验的预先声明验收标准。

## 不能做的事

- 不得把截图、视频或代码片段伪装成实际运行结果。
- 不得把第三方数据、模型或纹理默认为可商用。
- 不得在没有需求和实验依据时创建公共 Core 抽象。
- 不得将所有重建结果强制转换为 Mesh。
- 不得把远端 GitHub 状态称为本机工作树状态。
