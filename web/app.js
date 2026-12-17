const $ = id => document.getElementById(id);
const NAMES = {1: 'الأصفر', '-1': 'الأحمر'};
const LEVELS = ['رايق', 'مركّز', 'ما يرحم'];
const cfg = {mode: 'hva', agents: {1: {algo: 'ab', level: 1}, '-1': {algo: 'mcts', level: 1}}};
let game, token = 0, busy = false, paused = false;

const face = '<svg viewBox="0 0 100 100"><path d="M35 38v7M65 38v7M32 62q18 17 36 0"/></svg>';
const disc = (p, extra = '') => `<i class="disc ${p === 1 ? 'y' : 'r'} ${extra}">${face}</i>`;
const isAI = p => cfg.mode === 'ava' || (cfg.mode === 'hva' && p === -1);
const over = () => game.winner || game.draw;

async function api(path, body) {
  const res = await fetch('/api/' + path, {method: 'POST', body: JSON.stringify(body)});
  if (!res.ok) throw new Error(res.status);
  return res.json();
}

function button(text, on, click) {
  const b = document.createElement('button');
  b.textContent = text;
  b.setAttribute('aria-pressed', on);
  b.onclick = click;
  return b;
}

function settings() {
  for (const b of $('mode').querySelectorAll('button')) b.setAttribute('aria-pressed', b.dataset.v === cfg.mode);
  $('agents').replaceChildren(...[1, -1].filter(isAI).map(p => {
    const set = document.createElement('fieldset'), a = cfg.agents[p];
    set.innerHTML = `<legend>عقل ${NAMES[p]}</legend>`;
    const pick = (key, value, text) => button(text, a[key] === value, () => { a[key] = value; start(); });
    set.append(pick('algo', 'ab', 'Alpha-Beta'), pick('algo', 'mcts', 'MCTS'));
    const row = document.createElement('fieldset');
    row.append(...LEVELS.map((t, i) => pick('level', i, t)));
    set.append(row);
    return set;
  }));
}

function render(last) {
  const win = new Set(game.line.map(String));
  $('board').className = over() ? 'over' : '';
  $('board').innerHTML = game.board.flatMap((row, r) => row.map((p, c) => {
    const fresh = last && last.col === c && last.row === r;
    return `<div class="cell ${win.has(`${r},${c}`) ? 'win' : ''}" style="--from:-${(r + 1) * 115}%">` +
      `<div class="hole">${p ? disc(p, fresh ? 'drop' : '') : ''}</div></div>`;
  })).join('');
  const human = !over() && !busy && !isAI(game.turn);
  [...$('cols').children].forEach((b, c) => {
    b.disabled = !human || game.board[0][c] !== 0;
    b.innerHTML = disc(game.turn);
  });
  $('status').classList.toggle('busy', busy);
  $('status').textContent = game.winner ? `${NAMES[game.winner]} صفّها!` : game.draw ? 'تعادل!'
    : busy ? `${NAMES[game.turn]} يفكّر` : paused ? 'موقّفين شوي' : `دور ${NAMES[game.turn]}`;
}

async function move(col) {
  const id = token, player = game.turn, ai = col === undefined;
  busy = true;
  render();
  try {
    const next = ai
      ? await api('ai', {moves: game.moves, ...cfg.agents[player]})
      : await api('state', {moves: [...game.moves, col]});
    if (id !== token) return;
    game = next;
    busy = false;
    const c = next.moves.at(-1), row = next.board.findIndex(r => r[c] !== 0);
    render({col: c, row});
    $('note').textContent = ai ? `${NAMES[player]} اختار العمود ${c + 1} خلال ${(next.ms / 1000).toFixed(2)} ثانية` : '';
    if (over()) finish(); else schedule();
  } catch {
    if (id !== token) return;
    busy = false;
    render();
    $('status').textContent = 'انقطع الاتصال بالخادم';
    $('note').textContent = 'تأكد إن server.py شغال، ثم اضغط «أعد الجولة».';
  }
}

function schedule() {
  const id = token;
  if (paused || over() || !isAI(game.turn)) return;
  setTimeout(() => { if (id === token && !paused && !busy) move(); }, 700);
}

function finish() {
  const w = game.winner;
  $('endTitle').textContent = !w ? 'ولا أحد!' : cfg.mode === 'hva' ? (w === 1 ? 'كفو عليك!' : 'الآلة أخذتها') : `${NAMES[w]} فاز!`;
  $('endText').textContent = `${w ? 'أربعة على خط' : 'امتلأت الرقعة'} بعد ${game.moves.length} حركة.`;
  $('end').hidden = false;
  if (!w) return;
  for (let i = 0; i < 40; i++) {
    const s = document.createElement('i');
    s.className = 'confetti ' + (i % 3 ? (w === 1 ? 'y' : 'r') : '');
    s.style.cssText = `left:${Math.random() * 100}%;--x:${Math.random() * 160 - 80}px;animation-delay:${Math.random()}s;` + (i % 3 ? '' : 'background:var(--blue)');
    s.onanimationend = () => s.remove();
    document.body.append(s);
  }
}

function start() {
  token++;
  busy = paused = false;
  game = {moves: [], board: Array.from({length: 6}, () => Array(7).fill(0)), turn: 1, winner: 0, draw: false, line: []};
  $('end').hidden = true;
  $('note').textContent = cfg.mode === 'ava' ? '' : 'اضغط فوق العمود، أو استخدم الأرقام من 1 إلى 7.';
  $('pause').hidden = cfg.mode !== 'ava';
  $('pause').textContent = 'وقّف لحظة';
  settings();
  render();
  schedule();
}

for (let c = 0; c < 7; c++) {
  const b = document.createElement('button');
  b.setAttribute('aria-label', `العمود ${c + 1}`);
  b.onclick = () => move(c);
  $('cols').append(b);
}
$('board').onclick = e => {
  const cell = e.target.closest('.cell');
  if (cell) $('cols').children[[...$('board').children].indexOf(cell) % 7].click();
};
document.onkeydown = e => { if (e.key >= '1' && e.key <= '7') $('cols').children[e.key - 1].click(); };
for (const b of $('mode').querySelectorAll('button')) b.onclick = () => { cfg.mode = b.dataset.v; start(); };
$('restart').onclick = $('again').onclick = start;
$('new').onclick = () => { cfg.mode = 'hva'; cfg.agents = {1: {algo: 'ab', level: 1}, '-1': {algo: 'mcts', level: 1}}; start(); };
$('look').onclick = () => $('end').hidden = true;
$('pause').onclick = () => {
  if (over()) return;
  paused = !paused;
  $('pause').textContent = paused ? 'كمّل' : 'وقّف لحظة';
  if (!busy) { render(); schedule(); }
};
const words = ['صبر؟', 'ذكاء؟', 'تخطيط؟', 'تركيز؟'];
let w = 0;
setInterval(() => { const n = $('word').cloneNode(); n.textContent = words[++w % words.length]; $('word').replaceWith(n); }, 2600);
document.querySelector('.band div').textContent = 'أربعة على خط ● فكّر قبل ترمي ● انتبه للقطر ● '.repeat(8);
start();
