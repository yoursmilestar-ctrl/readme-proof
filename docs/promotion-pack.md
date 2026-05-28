# Promotion Pack

No copy below asks for stars, mutual promotion, or fake engagement.

## GitHub Description

A Codex skill and local CLI that proves your README still matches your repo.

## GitHub Topics

`codex-skill`, `readme`, `documentation`, `docs-drift`, `developer-tools`, `open-source`, `python`, `cli`, `quality-assurance`, `agent-workflow`

## Release v0.1.0 Notes

README Proof v0.1.0 is a local-first README audit workflow for maintainers who want to catch stale docs before users do.

It checks local Markdown links, inline path references, common README sections, Python/Node project metadata mismatches, and optional quick-start commands. Command execution is opt-in, and install commands are skipped unless explicitly allowed.

This first release includes the Codex skill, CLI, demo fixture, generated demo report, tests, and contribution docs.

## X / Twitter

I built README Proof: a small Codex skill + CLI that checks whether your README still matches your repo.

It catches stale links, missing demo files, outdated install commands, and optionally tests quick-start commands locally.

No API key. No GitHub token. Verification before generation.

## Xiaohongshu

做了一个给开源项目用的小工具：README Proof。

它不是 README 生成器，而是帮你检查 README 里写的东西还对不对：

- 本地链接是否失效
- 示例文件是否真的存在
- 安装命令是否和项目结构匹配
- quick start 命令是否能跑

默认不执行命令，需要你显式开启。适合发布 GitHub 项目前自查。

## Jike

做了一个 Codex skill + 本地 CLI：README Proof。

很多项目的 README 不是没人写，而是写完之后慢慢失真。这个工具先验证 README：链接、路径、安装命令、quick start，再让 Codex 根据证据做最小修复。

定位不是“AI 帮你生成更长文档”，而是“发布前证明文档没骗用户”。

## Reddit / Hacker News

README Proof is a small local CLI and Codex skill for detecting README drift before publishing a repo.

It checks local Markdown links, inline paths, missing common sections, Python/Node metadata mismatches, and optionally executes shell code fences with conservative safety screening. It does not use an API key or require GitHub auth.

The goal is not to generate more documentation. It is to verify that the documentation users copy first is still true.

## Product Hunt Tagline

Prove your README still matches your repo.

## 60-second Demo Script

1. Show a README with `pip install -e .`, a missing demo command, and a missing `CONTRIBUTING.md` link.
2. Run `readme-proof audit --project examples/broken-python-app --execute --portable`.
3. Show the report: 4 errors, 3 warnings.
4. Highlight that install commands were skipped by default.
5. Open the Codex skill file and explain that Codex can now fix the README based on evidence.
6. Re-run the audit after fixes in a future demo to show a clean report.

## Three Intro Images

Image 1:

Title: `Your README is a contract. Is it still true?`
Subtitle: `README Proof checks docs against the repo before users copy broken commands.`

Image 2:

Title: `Verification before generation`
Subtitle: `Missing links, stale paths, install mismatch, optional command execution.`

Image 3:

Title: `Built for Codex workflows`
Subtitle: `Audit locally, fix minimally, re-run until the README is proven.`
