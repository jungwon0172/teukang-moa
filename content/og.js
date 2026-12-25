// 공유 이미지 만들기: node content/og.js [글꼴 폴더]   (Playwright와 Chrome 필요)
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
const root = path.join(__dirname, '..'), list = JSON.parse(fs.readFileSync(path.join(__dirname, 'og.json'), 'utf8'));
const C = { culture: '#96601F', public: '#35586B', business: '#7A3B33', salon: '#6A4A6E', oneday: '#3E5C50' };
const fdir = process.argv[2], face = fdir ? fs.readdirSync(fdir).filter(f => f.endsWith('.ttf')).map(f => `@font-face{font-family:${/Serif/.test(f) ? 'S' : 'P'};font-weight:100 900;src:url(data:font/ttf;base64,${fs.readFileSync(path.join(fdir, f)).toString('base64')})}`).join('') : '';
const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;');
(async () => {
  const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1200, height: 630 } });
  await p.setContent(`<style>${face}*{box-sizing:border-box}body{margin:0;background:#EFEEE6;width:1200px;height:630px;padding:56px;font-family:P,'Noto Sans KR',sans-serif;color:#20262B;word-break:keep-all}.t{height:518px;display:flex;background:#F8F7F1;border-radius:18px;overflow:hidden;position:relative}.l{width:170px;color:#fff;display:flex;align-items:center;justify-content:center;border-right:5px dashed #F8F7F1}.l span{writing-mode:vertical-rl;font:700 40px S,serif;letter-spacing:.12em}.r{flex:1;padding:0 64px;display:flex;flex-direction:column;justify-content:center}h1{font:700 74px/1.3 S,'Noto Serif KR',serif;margin:0 0 26px;white-space:pre-line;letter-spacing:-.02em}p{font-size:34px;margin:0;color:#4F565D}.n{position:absolute;width:44px;height:44px;border-radius:50%;background:#EFEEE6;left:146px}</style><div class="t"><div class="l"><span>특강모아</span></div><i class="n" style="top:-22px"></i><i class="n" style="bottom:-22px"></i><div class="r"><h1></h1><p></p></div></div>`);
  await p.evaluate(() => document.fonts.ready); fs.mkdirSync(path.join(root, 'og'), { recursive: true });
  for (const o of list) {
    await p.evaluate(([o, c]) => { document.querySelector('.l').style.background = c; const h = document.querySelector('h1'); h.textContent = o.t; document.querySelector('p').textContent = o.s; let z = 74; h.style.fontSize = z + 'px'; while ((h.offsetHeight > 300 || h.scrollWidth > h.clientWidth) && z > 40) h.style.fontSize = (z -= 3) + 'px'; }, [o, C[o.c]]);
    await p.evaluate(() => document.fonts.ready); await p.screenshot({ path: path.join(root, o.f), type: 'jpeg', quality: 82 });
  }
  await b.close(); console.log(list.length + '장');
})();
