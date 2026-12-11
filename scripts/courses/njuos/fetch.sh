#!/bin/sh
# 重新抓取 njuos 的外部素材（缓存 .staging/course-cache/njuos/，不进仓库）。
#
# 1) 课程大纲与讲义原文（30 讲 + 9 MiniLab + 实验须知）：jyywiki.cn 是 Next.js 站点，
#    页面 HTML 的 __NEXT_DATA__ 里：
#    - 讲义页（lect*.md）：props.pageProps.rawSource = 渲染后的幻灯片 HTML
#    - 实验页（labs/*.md）：props.pageProps.source.compiledSource = Nextra MDX
#    提取脚本：.staging/course-cache/extract_mdx.mjs（node 运行，桩 JSX 还原成 Markdown 文本）
# 2) B 站合集 7587348（2026 春 30 讲）的分集 BV 号：
#    curl -H "Referer: https://space.bilibili.com/202224425" \
#      "https://api.bilibili.com/x/polymer/web-space/seasons_archives_list?mid=202224425&season_id=7587348&page_num=1&page_size=30"
#    BV 号已固化在 scripts/courses/njuos/course.py 的 VID 表里。
#
# 手动流程（2026-12-11 实际执行）：
#   UA="Mozilla/5.0 ..."; for i in $(seq 1 30); do
#     curl -sL -A "$UA" "https://jyywiki.cn/OS/2026/lect$i.md" -o lect$i.html
#   done
#   node extract_mdx.mjs <输入目录> <输出目录>
set -e
echo "本脚本是文档化的抓取说明；重抓时按上面的命令手动执行（jyywiki 结构可能变化）。"
