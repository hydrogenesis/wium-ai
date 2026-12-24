# AI Money · Author files · v1.6

Jia Tian · tj@wium.ai · 24 December 2026

This folder contains the bilingual source files for the two papers. Keep this folder outside the public web root. The two editable PowerPoint decks in dist/downloads include the speaker notes and embedded chart workbooks.

- AI-Money-I builds the 9-page theory restatement in each language.
- AI-Money-II builds the 14-page bonds and equity paper in each language.
- Each manuscript shares its bilingual content across en.tex and zh.tex. The layout file sets fonts, page geometry and links. The paper file identifies the sections. A change to a shared section can affect both languages.

## Rebuild

From the release root, use Python 3.9 or later and a configured XeLaTeX installation with the packages listed in layout.tex. The original Linux typesetting setup used Noto Serif CJK SC, Noto Sans CJK SC, IBM Plex Sans, Cormorant Garamond, and the P052 family from URW Base35. Adjust the P052 font path in both layout files on systems that store the files outside /usr/share/fonts/opentype/urw-base35/. Fonts and TeX distributions are not included.

    python3 -B sources/build.py ../rebuilt

Select a new directory outside dist/. The script runs two passes for each edition. It leaves the reviewed downloads untouched. Inspect fonts, links, page breaks and theorem numbers before using a new build. PDF IDs and typesetting dates can change between builds.

## 中文说明

此目录保存两篇论文的中英文排版源码。每篇共用一份正文，用 en.tex 和 zh.tex 选择语言。运行上面的命令会在新的目录中生成四个 PDF，不会改动现有发布文件。编译需 XeLaTeX 和上列字体，其他操作系统请先调整 layout.tex 中 P052 字体路径。当前版本已在原排版环境中重编，两次排版的 46 页文字和画面逐页一致。

演示文稿本身是可编辑的 PPTX，位于 dist/downloads/。网页的 HTML、CSS 和 JavaScript 都在 dist/ 下。网页读者可以下载论文及演示全集和数值检查脚本。历史 v1.4 专著与 Lean 存档使用当时的编号。
