// node demo/record.cjs [outdir]: types the demo in Chromium, one picture per keystroke, then makes demo.gif and demo.mp4.
// Needs playwright and ffmpeg. Text between marks: "<n" is n backspaces, "~n" waits n milliseconds.
const { chromium } = require('playwright'), fs = require('fs'), path = require('path'), { execFileSync } = require('child_process');
const out = path.resolve(process.argv[2] || __dirname), tmp = fs.mkdtempSync('/tmp/mise-demo-');
const W = 1200, H = 675, SCALE = 1.6;
const back = s => `<${s.length}`;
const SCRIPT = ['~400', 'Roast at 325°F for 20 minutes', '~800', back('20 minutes'), '45 minutes', '~700', back('45 minutes'), '1 hour', '~700', back('1 hour'), '3 hours', '~800', '.\n',
  'Whisk in 1/2 cup', '~700', back('1/2 cup'), '3 cups', '~800', ' of milk.\n',
  'Cook over low heat', '~700', back('low heat'), 'medium heat', '~700', back('medium heat'), 'high heat', '~800', '.\n',
  'Chill for 2 days', '~700', back('2 days'), 'overnight', '~400', '.', '~2500'];
let seed = 7; const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647;
const states = []; let text = '';
const push = (ms, caret = true) => states.push({ text, caret, ms: Math.round(ms / 10) * 10 });
for (const s of SCRIPT) {
  if (s[0] === '~') { let left = +s.slice(1), on = true; while (left > 0) { push(Math.min(left, 500), on); on = !on; left -= 500; } }
  else if (s[0] === '<') for (let i = 0; i < +s.slice(1); i++) { text = text.slice(0, -1); push(i ? 40 : 120); }
  else for (const c of s) { text += c; push(c === '\n' ? 260 : c === ' ' ? 90 + rnd() * 40 : 60 + rnd() * 50); }
}
(async () => {
  const font = fs.readFileSync(path.join(__dirname, '../fonts/allo/MiseSans-Regular.woff2')).toString('base64');
  const b = await chromium.launch(), p = await b.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: SCALE });
  await p.setContent(`<style>@font-face{font-family:Mise;src:url(data:font/woff2;base64,${font})}
    body{margin:0;background:#fff;color:#111;font-family:Mise}
    #t{position:absolute;left:88px;top:124px;font-size:64px;line-height:1.62;letter-spacing:0;white-space:pre;font-feature-settings:"ss01","ss02"}
    #t div{height:1.62em}i{display:inline-block;width:4px;height:1.05em;margin:0 -4px 0 2px;vertical-align:-.17em;background:#111}
    </style><div id="t"></div>`);
  await p.evaluate(() => document.fonts.load('64px Mise'));
  const list = [];
  for (const [n, s] of states.entries()) {
    await p.evaluate(({ text, caret }) => {
      const t = document.getElementById('t'), L = text.split('\n'); t.textContent = '';
      L.forEach((l, i) => { const d = document.createElement('div'); d.append(l || '\u200b'); if (i === L.length - 1 && caret) d.append(document.createElement('i')); t.append(d); });
    }, s);
    const f = path.join(tmp, `${String(n).padStart(4, '0')}.png`); await p.screenshot({ path: f });
    list.push(`file '${f}'\nduration ${s.ms / 1000}`);
  }
  await b.close();
  list.push(list.at(-1).split('\n')[0]); fs.writeFileSync(path.join(tmp, 'list.txt'), list.join('\n'));
  const input = ['-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', path.join(tmp, 'list.txt')];
  execFileSync('ffmpeg', [...input, '-vf', `scale=${W}:${H}:flags=lanczos,split[a][b];[a]palettegen=max_colors=64:stats_mode=full[p];[b][p]paletteuse=dither=none:diff_mode=rectangle`, '-fps_mode', 'vfr', '-loop', '0', path.join(out, 'demo.gif')]);
  execFileSync('ffmpeg', [...input, '-vf', 'fps=30,format=yuv420p', '-c:v', 'libx264', '-crf', '14', '-preset', 'slow', '-movflags', '+faststart', path.join(out, 'demo.mp4')]);
  console.log(states.length, 'frames,', states.reduce((a, s) => a + s.ms, 0) / 1000, 's', tmp);
})();
