# wium.ai · v1.7

**AI Money · Noncommutative Monetary Theory** A $100 repair bill opens a 22-section story about rights, payment timing and the value of information.

**AI 货币 · 非交换货币理论** 从一张 100 刀的修车单开始，读者可以自己算清剩下的权利、途中要垫多少钱，以及出发前的路况消息值多少。

Jia Tian · tj@wium.ai · 24 December 2026

## 发布与预览

将完整解压目录交给 Claude Code，部署说明见 CLAUDE.md。静态网站仅需发布 dist/ 的内容，默认英文。中文入口为 /?lang=zh 。作者源码与交接文件保留在网站根目录之外。

    python3 -B verify.py
    python3 -B check_examples.py
    python3 -m http.server 8080 --bind 127.0.0.1 --directory dist

## 确认线上版本

首页书名上方应显示 v1.7。英文和中文书名都沿用原版布局，金色小字在书名下方。部署完成后用以下命令检查实际返回的首页、语言入口、版本文件及三份样式和脚本，再用完整检查核对全部下载。

    python3 -B verify.py https://wium.ai --quick
    python3 -B verify.py https://wium.ai

## Files

| Path | Purpose |
| --- | --- |
| dist/version.txt | v1.7 and the SHA-256 digest of the deployed homepage |
| dist/index.html | English and Chinese long-form site with 22 chapters |
| dist/downloads/AI-Money-v1.7.zip | All six reviewed documents, also available individually |
| dist/downloads/Wium-Checks-v1.7.zip | Numerical examples and optional symbolic checks |
| ATTACHMENTS.md | Page and result numbering for both papers and the slides |
| sources/ | Bilingual XeLaTeX sources for the four PDFs |
| checks/ | Source audit, executable checks, local results and unused reader-test sheets |
| SHA256SUMS | Digests of all public files |

For local preview open http://127.0.0.1:8080/ after running the commands above. Only the contents of dist/ belong in the public site. The source files and deployment instructions stay outside it.

第 22 节列出了最新六份文件、算例索引、符号表、来源及单独存放的历史材料。完整 ZIP 供部署使用，读者下载的两个 ZIP 都不包含运维说明。
