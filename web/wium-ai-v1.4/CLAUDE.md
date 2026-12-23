# Deploy wium.ai v1.4

The release contains a bilingual, single-page publication by Jia Tian. Only dist/ is public. The site is prebuilt, with no server application, database, client API, tracker, CDN, build step or environment variables. The browser renders MathML. Serve from the domain root.

## Same-version update

Keep v1.4. Replace the previous assets together. The Chinese edition now displays cash amounts in 刀, including the bill, sliders and results. The English edition, calculation rules, proof files and English submission archive are unchanged. Revalidate the home page and query-string variants, app.js, the Chinese PDF and the research ZIP in every active cache. Compare all ten files with SHA256SUMS after rollout.

## Procedure

1. In the directory containing this file, run the offline verification command below. Inspect the existing wium.ai hosting layout, virtual host, TLS termination, cache policy and deployment procedure. Respect unrelated files and routes, existing redirects, and any custom verification or certificate files. Do not change DNS or issue new certificates as part of this handoff.
2. Prepare a separate release directory. Copy the contents of dist/ there with their subdirectories intact. Keep the previous root or release available for rollback. Do not publish the enclosing directory, this file, verify.py or SHA256SUMS. The Nginx fragment is optional and only applies if the site already uses Nginx.
3. Serve index.html as the default document. Use UTF-8. Serve .css as text/css, .js as text/javascript or application/javascript, .svg as image/svg+xml, .pdf as application/pdf, .lean as text/plain and .zip as application/zip. The download links are same-origin. Avoid serving index.html for missing files. Keep HTML, app.js and style.css revalidatable on updates. Preserve existing security headers and make sure local scripts, styles and images can load. The site has no inline script.
4. Verify the staged files. For a host that uses a current symlink, atomically switch it to the new release once the candidate is ready. Otherwise use the host's native deployment mechanism. Validate any edited configuration with the server's config checker before reloading. Refresh stale caches for the updated assets.
5. Run the online verification against the canonical HTTPS origin. It compares the served, decoded bytes with this release. Any CDN rewriting may affect that comparison. Investigate a mismatch and revert the release pointer if production is impaired. Preserve the candidate for diagnosis. Report the deployed URL, status, checks and rollback location.

~~~sh
python3 verify.py
# Run this after the switch
python3 verify.py https://wium.ai
~~~

## Acceptance checks

- A fresh request for / opens in English even on a Chinese browser. No remembered language overrides the URL. /?lang=zh opens Chinese. Use /?lang=en for explicit English. Switching languages keeps the section and inputs. Test the mobile contents button and the desktop side rail.
- Swap order on the receipt. Check ¥40 and ¥30 in English. Switch to Chinese and confirm the receipt shows 100 刀 and the balance alternates between 40 刀 and 30 刀. At /#choice, quotes 60, 65 and 71 accept both vouchers, only the better one and neither.
- At /#battery, capacity 3 yields equal stored energy. At /#lunch, flexible dates make either pass useful. At /#policy, 80 percent gives gains of 6 and 2.40.
- At /#lattice, (0,3) fails and (3,2) works. At /#lie, verify the two matrices and the bracket. At /#geometry, a 100-yuan bill gives 10, 20 and 30 depending on placement. Reducing the bill to 60 gives just two possible balances. At /?lang=zh#scope, check the conditional arithmetic statement.
- At /#downloads verify the two 22-page PDFs, two Lean files and both ZIPs. Never upload to arXiv as part of site deployment. No submission, publication or license selection is implied by this package.

## 给部署者

仅部署 dist/ 内的文件。先在新目录验证，再按已有方式切换，保留旧版以便回滚。入口默认英文，中文直达 /?lang=zh。保留 v1.4 版本号和资源路径。请刷新首页、带语言参数的页面、脚本、中文 PDF 和研究压缩包的缓存。中文显示金额用“刀”，第 5 节“单位元”和第 11 节“生成元”保持原文。无需重编译专著或证明。线上核验后请给出结果及可回滚路径。

