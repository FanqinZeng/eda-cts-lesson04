# 算法深讲版：本地验收完成，正在更新公开站点

2026-12-08 / Asia/Shanghai。本轮按用户反馈重制双语算法视频：16个语义场景，48个中英配对讲解单元，每种配音421.67秒。增加同步伪代码、逐步数值、多角度控制变量案例和优势/代价对照。

新增数值对照、完整成片解码、桌面及手机真实Edge、长字幕与全屏切换均通过；讲义、章节和全文稿已同步生成。当前新版本正在发布，尚未以旧线上报告冒充新版验收。原版证据在docs/qa/releases/initial-20261208。

## 前序发布记录

# 公开发布已验收

2026-12-08 / Asia/Shanghai。课程已公开发布：[打开课程](https://fanqinzeng.github.io/eda-cts-lesson04/) · [English](https://fanqinzeng.github.io/eda-cts-lesson04/?lang=en) · [源码仓库](https://github.com/FanqinZeng/eda-cts-lesson04)。

生产提交 `3dba35acb7034a133b877787014fcb736316dc73`，[GitHub Actions 48003544503](https://github.com/FanqinZeng/eda-cts-lesson04/actions/runs/48003544503) completed/success。公开 HTTPS 的25项资源与本地成品一致；实际 Edge 线上完整学习路径、真实 CPython 输出/异常/停止/超时/返回恢复、影片播放/章节跳转/语种与字幕切换均已通过。单片 141.57 秒，两种独立配音画面，均已完整解码。

本课按 eda-lesson-studio v2.1.0 制作，冻结副本和散列可复核。数值对照 144 组确定性输入。修复了独立审阅中可复现的问题，复测通过。尚未进行实体触屏测试与全片人工听审。报告在 docs/qa/deployment.json、public-resources.json、browser-online.json、player-online.json 和 media.json。后续仅文档提交不改变线上 site 内容。

## 本地制作与验收记录

# CTS Lesson 04

2026-12-08 / Asia/Shanghai. Stage: local course delivery and verification complete.

Issue #50; pinned upstream 003bcd49e3794e6cfd2680181cdbd347d673ad07, courses/learn_clock_tree/module02-01-h-tree.

Skill v2.1.0 frozen in docs/skill-history/v2.1; hashes recorded in docs/skill-transfer.json.

Five Node checks pass, including 144 deterministic JS/Python comparisons. Edge passed nine browser check groups and independent English/Chinese player checks. Full media decoding passed for both 141.57-second 1080p30 H.264/AAC films. See docs/qa for verification evidence. Public deployment is tracked separately. Physical touchscreen testing and full human listening review were not performed.
