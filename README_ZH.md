# git-wrapped

**1 秒把任意本地 Git 仓库生成高颜值“年度编程报告（Year in Code）”HTML 页面。零依赖，100% 本地离线。**

[English](./README.md) | [简体中文](./README_ZH.md)

[![CI](https://github.com/chanceline-max/git-wrapped/actions/workflows/ci.yml/badge.svg)](https://github.com/chanceline-max/git-wrapped/actions/workflows/ci.yml)
![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue)
![Zero Dependencies](https://img.shields.io/badge/dependencies-0-brightgreen)
![Offline](https://img.shields.io/badge/privacy-100%25%20offline-purple)
![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)

![git-wrapped 2026 年度编程报告预览，包含 66 条演示提交](./assets/preview.png)

## 为什么做 git-wrapped？

很多在线年度编程报告需要授权 GitHub OAuth，而且统计不到公司内网或私有仓库。**git-wrapped** 只是一个零依赖的纯 Python 标准库脚本，直接分析本地 `git log`，1 秒生成暗黑风、适合截图分享的年度编程总结页。

## 核心亮点

- **开发者人格标签**：根据提交时段自动判定你的编码节律（深夜架构师 / 周末战神 / 早鸟构建者 / 稳定输出者）。
- **核心年度指标**：总提交数、新增/删除代码行数、活跃天数、最长连续提交天数、周五下班后提交次数。
- **可视化图表**：月度提交趋势、24 小时编码分布、高频文件后缀、热点文件与贡献者排行。
- **100% 离线隐私**：不联网、不装任何第三方包，私密项目也能安心跑。

## 快速开始

在任意本地 Git 仓库中直接运行，无需克隆：

```bash
# macOS / Linux
curl -fsSLo git_wrapped.py https://raw.githubusercontent.com/chanceline-max/git-wrapped/main/git_wrapped.py && python3 git_wrapped.py --year 2026
```

```powershell
# Windows PowerShell
curl.exe -fsSLo git_wrapped.py https://raw.githubusercontent.com/chanceline-max/git-wrapped/main/git_wrapped.py; if ($LASTEXITCODE -eq 0) { python git_wrapped.py --year 2026 }
```

也可以克隆仓库：

```bash
git clone https://github.com/chanceline-max/git-wrapped.git
cd git-wrapped

# 分析任意本地 Git 仓库
python3 git_wrapped.py /path/to/repo --year 2026 -o wrapped.html

# 也可以在任意 Git 仓库根目录运行脚本
python3 /path/to/git-wrapped/git_wrapped.py --year 2026 -o wrapped.html

# 可选：按作者筛选
python3 git_wrapped.py /path/to/repo --author "你的名字"
```

用浏览器打开生成的 `git-wrapped-2026.html` 即可查看或截图分享。

## 本地验证

```bash
python test_git_wrapped.py
```

标准库测试套件覆盖 Git 历史解析、年份筛选、连续提交天数、人格分类、HTML 转义、空报告和 CLI 参数。

## 开源协议

[MIT](./LICENSE)

## 相关项目

- [TokenTrim](https://github.com/chanceline-max/tokentrim)——完全离线地脱敏敏感信息、压缩杂乱日志，并将文件打包成干净的大模型提示词。
