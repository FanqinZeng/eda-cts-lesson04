# 算法深讲版已更新并公开验收

2026-12-08 / Asia/Shanghai。[打开课程](https://fanqinzeng.github.io/eda-cts-lesson04/) · [English](https://fanqinzeng.github.io/eda-cts-lesson04/?lang=en)。本轮按用户反馈重制两种配音影片，每种421.67秒，16个章节、48个中英配对讲解单元。同步伪代码、逐步计算、多角度案例和公平对照呈现优势及代价；字幕与讲义已同步。

生产提交`f4fdd43f9387a336c56f43a483bddd69b59f7c71`，[Actions 48008541864](https://github.com/FanqinZeng/eda-cts-lesson04/actions/runs/48008541864) completed/success。25项公开资源、实际线上Edge完整学习路径与Python、双语播放与章节跳转均通过；375px的长双语字幕、关闭/恢复、全屏与返回也已实际验收。本课两部影片均完整解码、非静音，实际代表帧和独立审查通过。未做逐秒人工听审或真机触屏测试。

本轮证据：docs/qa/deployment.json、media.json、browser-online.json、player-online.json、mobile-captions-online.json、public-resources.json和independent-review.json。原短片发布证据保存在docs/qa/releases/initial-20261208。文档提交不改变已部署site内容。

## 历史发布记录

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
