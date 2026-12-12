# Turtle Project · 龟龟项目

面向 A 股与港股研究的企业分析方法、风险新闻工具和项目架构文档。

当前公开内容包括 **龟龟skill 5.2.5（中文 / English）**、风险新闻工具源码，以及数据同步、计算、评分、扫描和回测等模块的设计说明。仓库并未包含架构文档所描述的全部运行系统；各部分的使用方式与完成状态见下文。

## 从这里开始

| 你想做什么 | 入口 |
|---|---|
| 使用中文 Skill 分析企业 | [中文说明](skill/README.md) · [中文 ZIP](skill/turtle-complete-v5.2.5-zh-CN.zip) |
| Use the English analysis Skill | [English guide](skill/translations/en/README.md) · [English ZIP](skill/turtle-complete-v5.2.5-en.zip) |
| 查看分析方法本体 | [中文入口](skill/skills/turtle-skill/SKILL.md) · [English entry](skill/translations/en/skills/turtle-skill/SKILL.md) |
| 了解风险新闻工具 | [模块说明](hk-risk-news/README.md) · [核心源码](hk-risk-news/core/) |
| 阅读整体架构和模块设计 | [文档索引](prompts/README.md) · [总架构](prompts/ARCHITECTURE_PROMPT.md) |

## 龟龟skill 5.2.5

下载一种语言的**完整版**，解压后把整个 `turtle-skill/` 放入宿主的 Skill 目录，保留参考文件和计算脚本。已有同语言旧版时，用新目录完整替换旧目录。可使用公开资料或附件，单模型即可开展研究。只有宿主支持且用户授权时才派有限子代理。

| 安装包 | 中文 | English |
|---|---|---|
| 完整版，一个入口包含以下三种研究 | [下载](skill/turtle-complete-v5.2.5-zh-CN.zip) | [Download](skill/turtle-complete-v5.2.5-en.zip) |
| 套件，含完整版、换仓兼容入口与独立尽调 | [下载](skill/turtle-skill-v5.2.5-zh-CN.zip) | [Download](skill/turtle-skill-v5.2.5-en.zip) |
| 只安装投资尽调 | [下载](skill/turtle-due-diligence-v5.2.5-zh-CN.zip) | [Download](skill/turtle-due-diligence-v5.2.5-en.zip) |

- **个股分析**先选经营基准，再核算六年现金回本与穿透回报。5.2.5 用同一份底稿记录实际采用的现金、债务、分红或承诺，处理重复扣减和期后付款。公开算例见[计算器说明](skill/skills/turtle-skill/references/calculator.md)。
- **弹性差换仓**在明确考虑从持仓 A 换到候选 B 时启动。先复用或补齐两家研究，再用相同本金比较反弹收益、下跌保护和换仓代价。共同反弹分别按起始与情景市盈率计算，区分经营和估值的影响。
- **投资尽调**按要求核查指定事项，或运行 V2.3 十方向 60 题完整尽调。常规分析中顺带核对的风险写入个股报告。

### 版本与验证

见[中文更新记录](skill/CHANGELOG.md)及[English changelog](skill/translations/en/CHANGELOG.md)。保留 5.2.2 和 0.4.0 历史下载。新版离线验证覆盖双语公式、独立解压运行、合成算例及源码与安装包一致性。旧版公开材料试跑中曾出现营运资金和项目付款解释不足。新版未做真实企业跨宿主复测，使用时需核实原件、归属和分配假设。

## 风险新闻工具

[hk-risk-news/](hk-risk-news/) 保留了关键词搜索辅助、新闻解析、股票名称映射、去重入库、数据库管理和调度脚本，另有部署记录及历史实现。

这是需要适配环境的工具源码。部分脚本仍采用固定工作目录，并依赖外部浏览器能力、股票别名数据和本地数据库；提供 `.env.example` 不代表所有入口已读取该配置。旧说明中的覆盖数量与运行记录不代表新环境已经具备相同数据或完成部署。

建议先阅读[模块说明](hk-risk-news/README.md)、[部署说明](hk-risk-news/docs/DEPLOYMENT.md)及对应源码，再配置独立研究环境。部分初始化路径包含重建表逻辑，运行前应核对目标数据库。克隆仓库不会自动安装定时任务，本次文档更新也未执行新闻采集或验证其在线数据源。

## 架构与模块文档

[prompts/](prompts/) 描述更广的股票研究框架：数据同步、统一计算、评分、每日扫描、发布、回测和模拟组合。其中的模块名与流程用于说明设计，不意味着对应完整代码已在本仓库公开。

主要原则是原始数据同步、统一计算落库、消费端读取统一结果，各模块保持明确职责。阅读时先看[总架构](prompts/ARCHITECTURE_PROMPT.md)，再按[索引](prompts/README.md)选择模块文档。独立企业分析 Skill 的现行方法以其自身入口及参考为准。

## 仓库结构

```text
turtle_project/
├── README.md                # 总说明与使用入口
├── README_ROOT.md           # 兼容旧链接的索引
├── skill/                   # 中文方法源码及双语 ZIP
│   ├── skills/turtle-skill/
│   └── translations/en/     # 英文完整源码
├── hk-risk-news/
│   ├── core/                # 新闻处理、映射、数据库和调度
│   ├── scripts/             # 批处理与调度安装脚本
│   ├── docs/                # 模块说明和历史部署记录
│   ├── examples/            # 配置示例
│   └── legacy/              # 历史实现
├── prompts/                 # 架构和模块设计说明
├── data/                    # 占位目录
├── logs/                    # 占位目录
└── output/                  # 占位目录
```

### 获取当前 Skill 分支

```bash
git clone --branch 龟龟skill https://github.com/wsadneal-debug/turtle_project.git
cd turtle_project
```

上述分支包含 5.2.5 双语 Skill 和本说明。只使用 Skill 时，直接下载上方对应语言的 ZIP 即可，无需安装新闻工具的 Python 依赖。

## 维护与许可说明

提交修改时请注明影响的模块、方法版本和实际验证结果。双语方法修改应同步核对公式与引用；研究输入、输出、账户凭据及运行数据库应保留在发布包之外。

旧版仓库说明标注 MIT，但当前文件树未提供对应的 `LICENSE` 正文；Skill 包也保留了许可由所有者决定的说明。本次更新不新增或变更许可授权，具体授权范围仍需由所有者明确。

文档更新日期：2026-12-12。
