// 全站檢查：建站（node scripts/build_site.mjs）之後、commit 之前跑一次
//   node scripts/check_site.mjs
// ✗ 錯誤＝一定要修（結束碼 1）；△ 提醒＝看一下，不一定要修。
// 只讀檔案，不會改任何東西。

import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const rel = p => path.relative(ROOT, p).replace(/\\/g, '/');
const SKIP_DIRS = new Set(['.git', 'node_modules', 'source', 'content', 'scripts']);
const errors = [], warns = [];
const err = m => errors.push(m), warn = m => warns.push(m);

// 1. 找出所有網頁
const pages = [];
(function walk(dir) {
  for (const f of fs.readdirSync(dir, { withFileTypes: true })) {
    if (SKIP_DIRS.has(f.name)) continue;
    const p = path.join(dir, f.name);
    if (f.isDirectory()) walk(p); else if (f.name.endsWith('.html')) pages.push(p);
  }
})(ROOT);

// 2. 每頁：站內連結、圖片 alt、SEO 標籤
for (const file of pages) {
  const html = fs.readFileSync(file, 'utf8');
  const r = rel(file);
  const base = (html.match(/<base href="([^"]+)"/) || [])[1];
  const from = base ? path.resolve(path.dirname(file), base) : path.dirname(file);
  // 只看 HTML 標籤上的連結；<script> 裡的樣板字串（${...}）略過
  const body = html.replace(/<script\b[\s\S]*?<\/script>/g, '').replace(/<base\b[^>]*>/g, '');
  for (const m of body.matchAll(/\s(?:href|src|poster)="([^"]*)"/g)) {
    const u = m[1].split('#')[0].split('?')[0];
    if (!u || /^(https?:|mailto:|tel:|data:|javascript:)/.test(u)) continue;
    let p = u.startsWith('/PB.github.io/') ? path.join(ROOT, u.slice('/PB.github.io/'.length))
      : u.startsWith('/') ? null : path.join(from, decodeURI(u));
    if (!p) { err(`${r}：連結 ${u} 用了網站根目錄開頭的 /，在 GitHub Pages 會少掉 /PB.github.io/`); continue; }
    if (u.endsWith('/')) p = path.join(p, 'index.html');
    if (!fs.existsSync(p)) err(`${r}：找不到 ${u}`);
  }
  for (const m of body.matchAll(/<img\b[^>]*>/g)) {
    if (!/\salt="[^"]+"/.test(m[0])) warn(`${r}：圖片沒有 alt 說明 ${(m[0].match(/src="([^"]+)"/) || [])[1] || ''}`);
  }
  if (r.startsWith('projects/') || r === 'index.html') {
    if (!/<meta name="description"/.test(html)) err(`${r}：缺少 meta description`);
    if (!/rel="canonical"/.test(html)) err(`${r}：缺少 canonical`);
    const og = (html.match(/property="og:image" content="[^"]*\/PB\.github\.io\/([^"]+)"/) || [])[1];
    if (!og) err(`${r}：缺少 og:image`);
    else if (!fs.existsSync(path.join(ROOT, og))) err(`${r}：og:image 檔案不存在 ${og}（跑 python scripts/make_og_images.py）`);
  }
}

// 2.5 CSS／JS 版本號要跟檔案內容一致（改了 style.css 卻沒重跑 build_site.mjs 會抓到）
{
  const { createHash } = await import('node:crypto');
  for (const file of pages) {
    const html = fs.readFileSync(file, 'utf8');
    for (const m of html.matchAll(/"(assets\/(?:css|js)\/[\w.-]+)\?v=([0-9a-f]+)"/g)) {
      const now = createHash('md5').update(fs.readFileSync(path.join(ROOT, m[1]))).digest('hex').slice(0, 8);
      if (m[2] !== now) { err(`${rel(file)}：${m[1]} 的版本號過期（跑 node scripts/build_site.mjs）`); break; }
    }
  }
}

// 3. 作品資料 ↔ 產生出來的頁面
const projects = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/projects.json'), 'utf8'));
const ids = new Set(projects.map(p => p.id));
for (const id of ids) if (!fs.existsSync(path.join(ROOT, `projects/${id}/index.html`))) err(`projects/${id}/ 還沒產生（跑 node scripts/build_site.mjs）`);
for (const f of fs.readdirSync(path.join(ROOT, 'content/projects'))) {
  const id = f.replace(/\.html$/, '');
  if (f.endsWith('.html') && !ids.has(id)) warn(`content/projects/${f} 在 projects.json 裡沒有對應的作品`);
}

// 4. sitemap 裡的網址都要有檔案
const sitemap = fs.readFileSync(path.join(ROOT, 'sitemap.xml'), 'utf8');
for (const m of sitemap.matchAll(/<loc>[^<]*\/PB\.github\.io\/([^<]*)<\/loc>/g)) {
  const p = path.join(ROOT, m[1], m[1] === '' || m[1].endsWith('/') ? 'index.html' : '');
  if (!fs.existsSync(p)) err(`sitemap.xml：${m[1] || '首頁'} 沒有對應的檔案`);
}

// 5. 不能公開的檔案（看 git 會上傳的檔案）
let tracked = [];
try {
  tracked = execFileSync('git', ['ls-files', '--cached', '--others', '--exclude-standard'], { cwd: ROOT, encoding: 'utf8' })
    .split('\n').filter(Boolean);
} catch { warn('不是 git 環境，跳過「不能公開的檔案」檢查'); }
for (const f of tracked) {
  if (/\.toe$/i.test(f)) err(`${f}：課堂 .toe 檔不能放上公開網站`);
  if (/^handouts\/av-perform\/(notes\.md|photos\/)/i.test(f)) err(`${f}：av-perform 的備忘稿／照片不能公開`);
  if (/^source\//.test(f)) err(`${f}：source/ 是原始素材，不該進 git（檢查 .gitignore）`);
  if (/\.(mp4|mov|webm)$/i.test(f)) {
    const mb = fs.statSync(path.join(ROOT, f)).size / 1048576;
    if (mb > 5) warn(`${f}：影片 ${mb.toFixed(1)}MB，超過 5MB（長影片建議改嵌入 YouTube／Vimeo）`);
  } else if (/^assets\/images\/.*\.(jpe?g|png)$/i.test(f) && !/\/og(-[\w-]+)?\.jpg$/.test(f)) {
    warn(`${f}：作品圖建議轉成 WebP（scripts/convert_project.py）`);
  }
}

// 結果
for (const m of errors) console.log('✗ ' + m);
for (const m of warns) console.log('△ ' + m);
console.log(errors.length || warns.length
  ? `\n${pages.length} 頁檢查完：${errors.length} 個錯誤、${warns.length} 個提醒`
  : `✓ ${pages.length} 頁檢查完，沒有問題`);
process.exit(errors.length ? 1 : 0);
