// 셈터 인터넷 속도 측정
// 서버: Cloudflare 공개 측정 서버(speed.cloudflare.com의 /__down, /__up, /meta)
// 방식: 여러 연결을 동시에 열어 정해진 시간 동안 받고/보내며, 처음 속도가 오르는 구간(워밍업)은 빼고 계산
// 측정 기록은 이 기기의 브라우저(localStorage)에만 저장하고 어디에도 보내지 않음
const $ = (id) => document.getElementById(id);
const KEY = 'semteo-speed-v1';
const MAX_KEEP = 50;
const BASE = 'https://speed.cloudflare.com';
const MB = 1e6;

// 셀룰러는 데이터를 아끼려고 시간·전송량 상한을 낮춤
const CFG = {
  wifi: { pings: 16, dl: { streams: 6, ms: 10000, cap: 1500 * MB }, ul: { streams: 4, ms: 9000, cap: 600 * MB, maxChunk: 16 * MB } },
  cell: { pings: 16, dl: { streams: 4, ms: 8000, cap: 200 * MB }, ul: { streams: 3, ms: 7000, cap: 60 * MB, maxChunk: 8 * MB } },
};
const GRACE_MS = 1500; // 연결이 빨라지는 처음 구간은 빼고 계산
const NAMES = { wifi: '와이파이', cell: '셀룰러' };

const mbps = (bps) => {
  if (bps == null || !isFinite(bps)) return '-';
  const v = bps / 1e6;
  return v >= 100 ? Math.round(v).toLocaleString('ko-KR') : v.toFixed(1);
};
const ms = (v) => (v == null || !isFinite(v) ? '-' : Math.round(v).toLocaleString('ko-KR'));
const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const sleep = (t) => new Promise((r) => setTimeout(r, t));
const now = () => performance.now();
const rnd = () => Math.random().toString(36).slice(2);

function load() {
  // v2 이전(연결 하나로 재던 방식) 기록은 속도가 낮게 잡혀서 비교에서 뺌
  try { const a = JSON.parse(localStorage.getItem(KEY) || '[]'); return Array.isArray(a) ? a.filter((r) => r && r.v >= 2) : []; } catch (e) { return []; }
}
function save(list) {
  try { localStorage.setItem(KEY, JSON.stringify(list.slice(0, MAX_KEEP))); } catch (e) { /* 저장 불가(사생활 보호 모드 등) */ }
}
function netType() {
  const r = document.querySelector('input[name="net"]:checked');
  return r ? r.value : 'wifi';
}

// ---------------------------------------------------------------- 계산 도우미
class Cancelled extends Error {}

// 시간 구간 [from, to]의 평균 속도(bps). samples: [[t(ms), 누적 바이트], ...]
export function windowRate(samples, from, to) {
  if (!samples.length) return 0;
  const at = (t) => {
    let prev = samples[0];
    if (t <= prev[0]) return prev[1];
    for (const s of samples) {
      if (s[0] >= t) {
        const f = (t - prev[0]) / Math.max(1e-9, s[0] - prev[0]);
        return prev[1] + (s[1] - prev[1]) * f;
      }
      prev = s;
    }
    return prev[1];
  };
  const dt = (to - from) / 1000;
  return dt > 0 ? ((at(to) - at(from)) * 8) / dt : 0;
}

// 최종 속도: 워밍업(최대 1.5초, 짧게 끝났으면 전체의 30%)을 뺀 나머지 구간의 평균
export function finalRate(samples) {
  if (samples.length < 2) return 0;
  const end = samples[samples.length - 1][0];
  const g = Math.min(GRACE_MS, end * 0.3);
  return windowRate(samples, g, end);
}

// 핑: 튀는 값(중앙값의 3배 넘음)을 뺀 중앙값, 지터: 연속한 핑 차이의 평균
export function pingStats(list) {
  const a = list.filter((v) => v > 0 && isFinite(v));
  if (!a.length) return { ping: null, jitter: null };
  const sorted = [...a].sort((x, y) => x - y);
  const med = sorted[Math.floor(sorted.length / 2)];
  const clean = a.filter((v) => v <= med * 3);
  const s2 = [...clean].sort((x, y) => x - y);
  const ping = s2[Math.floor(s2.length / 2)];
  let j = 0;
  for (let i = 1; i < clean.length; i++) j += Math.abs(clean[i] - clean[i - 1]);
  return { ping, jitter: clean.length > 1 ? j / (clean.length - 1) : 0 };
}

// ---------------------------------------------------------------- 측정 엔진
class Test {
  constructor(type, ui) {
    this.type = type;
    this.cfg = CFG[type];
    this.ui = ui;
    this.cancelled = false;
    this.ctrls = new Set();
    this.down = 0;
    this.up = 0;
    this.errors = [];
  }
  cancel() {
    this.cancelled = true;
    this.abortAll();
  }
  abortAll() { this.ctrls.forEach((c) => { try { c.abort(); } catch (e) { /* */ } }); }
  check() { if (this.cancelled) throw new Cancelled(); }
  ctrl() { const c = new AbortController(); this.ctrls.add(c); return c; }
  drop(c) { this.ctrls.delete(c); }

  // 연결된 Cloudflare 서버 위치(도시)만 읽음
  async meta() {
    const c = this.ctrl();
    const t = setTimeout(() => c.abort(), 4000);
    try {
      const r = await fetch(BASE + '/meta', { cache: 'no-store', signal: c.signal });
      const j = await r.json();
      const colo = j && j.colo;
      if (colo && typeof colo === 'object') return { city: colo.city || '', code: colo.iata || '' };
      return null;
    } catch (e) { return null; } finally { clearTimeout(t); this.drop(c); }
  }

  async ping() {
    const out = [];
    const n = this.cfg.pings;
    for (let i = 0; i < n + 1; i++) {
      this.check();
      const c = this.ctrl();
      const t = setTimeout(() => c.abort(), 3000);
      const url = BASE + '/__down?bytes=0&r=' + rnd();
      const t0 = now();
      try {
        const r = await fetch(url, { cache: 'no-store', signal: c.signal });
        await r.arrayBuffer();
        let rtt = now() - t0;
        try {
          const e = performance.getEntriesByName(url).pop();
          if (e && e.responseStart > 0 && e.requestStart > 0) rtt = e.responseStart - e.requestStart;
        } catch (e2) { /* */ }
        if (i > 0) out.push(rtt); // 첫 요청은 연결 만드는 시간이 섞여서 버림
        if (out.length) this.ui.ping(pingStats(out).ping, (i + 1) / (n + 1));
      } catch (e) {
        if (this.cancelled) throw new Cancelled();
      } finally { clearTimeout(t); this.drop(c); }
    }
    try { performance.clearResourceTimings(); } catch (e) { /* */ }
    return pingStats(out);
  }

  // 여러 연결로 동시에 받기
  async download() {
    const { streams, ms: dur, cap } = this.cfg.dl;
    let bytes = 0;
    let done = false;
    const t0 = now();
    const samples = [[0, 0]];
    const worker = async () => {
      while (!done) {
        const c = this.ctrl();
        let last = now();
        const watch = setInterval(() => { if (now() - last > 4000) c.abort(); }, 500); // 4초 넘게 멈추면 새로 연결
        try {
          const r = await fetch(BASE + '/__down?bytes=' + (100 * MB) + '&r=' + rnd(), { cache: 'no-store', signal: c.signal });
          const rd = r.body.getReader();
          for (;;) {
            const { done: end, value } = await rd.read();
            if (end) break;
            bytes += value.length;
            last = now();
            if (done) { c.abort(); break; }
          }
        } catch (e) {
          if (!done && !this.cancelled && !c.signal.aborted) { this.errors.push('다운로드: ' + (e.message || e)); await sleep(300); }
        } finally { clearInterval(watch); this.drop(c); }
      }
    };
    const ws = [];
    for (let i = 0; i < streams; i++) ws.push(worker());
    while (!done) {
      await sleep(200);
      const t = now() - t0;
      samples.push([t, bytes]);
      this.ui.speed(windowRate(samples, Math.max(0, t - 1000), t), t / dur);
      if (this.cancelled || t >= dur || bytes >= cap) done = true;
    }
    this.abortAll();
    await Promise.all(ws);
    this.check();
    this.down = bytes;
    return bytes ? finalRate(samples) : null;
  }

  // 여러 연결로 동시에 보내기 (요청이 끝날 때마다 보낸 양을 셈, 한 요청이 0.5초쯤 걸리도록 크기를 키움)
  async upload() {
    const { streams, ms: dur, cap, maxChunk } = this.cfg.ul;
    const buf = new Uint8Array(maxChunk);
    for (let i = 0; i < buf.length; i += 65536) crypto.getRandomValues(buf.subarray(i, Math.min(buf.length, i + 65536)));
    let bytes = 0;
    let done = false;
    const t0 = now();
    const samples = [[0, 0]];
    const worker = async () => {
      let size = 256 * 1024;
      while (!done) {
        const c = this.ctrl();
        const s = now();
        const limit = setTimeout(() => c.abort(), 8000);
        try {
          const r = await fetch(BASE + '/__up?r=' + rnd(), { method: 'POST', body: buf.slice(0, size), cache: 'no-store', signal: c.signal });
          await r.arrayBuffer();
          if (done) break;
          bytes += size;
          if (now() - s < 500 && size < maxChunk) size = Math.min(maxChunk, size * 2);
        } catch (e) {
          if (!done && !this.cancelled) {
            if (!c.signal.aborted) this.errors.push('업로드: ' + (e.message || e));
            size = Math.max(64 * 1024, size / 4);
            await sleep(300);
          }
        } finally { clearTimeout(limit); this.drop(c); }
      }
    };
    const ws = [];
    for (let i = 0; i < streams; i++) ws.push(worker());
    while (!done) {
      await sleep(200);
      const t = now() - t0;
      samples.push([t, bytes]);
      this.ui.speed(t > 600 ? windowRate(samples, Math.max(0, t - 2000), t) : 0, t / dur);
      if (this.cancelled || t >= dur || bytes >= cap) done = true;
    }
    this.abortAll();
    await Promise.all(ws);
    this.check();
    this.up = bytes;
    return bytes ? finalRate(samples) : null;
  }
}

// ---------------------------------------------------------------- 화면
let test = null;

function setLive(bps, label, frac) {
  $('live').textContent = bps == null ? '0' : mbps(bps);
  if (label) $('phase').textContent = label;
  if (frac != null) $('bar').style.width = Math.max(2, Math.min(100, frac * 100)) + '%';
}

function showResult(rec) {
  const prev = load().filter((r) => r.type === rec.type && r.t !== rec.t);
  let cmp = '';
  if (prev.length) {
    const avg = prev.reduce((s, r) => s + (r.down || 0), 0) / prev.length;
    const diff = avg ? Math.round((rec.down / avg - 1) * 100) : 0;
    cmp = '<p class="small">지난 ' + NAMES[rec.type] + ' 기록 ' + prev.length + '번의 평균 다운로드는 ' + mbps(avg) + 'Mbps예요. 이번이 ' +
      (diff >= 0 ? diff + '% 빨라요.' : Math.abs(diff) + '% 느려요.') + '</p>';
  }
  const where = rec.server ? ' · 측정 서버 ' + esc(rec.server) : '';
  $('result').innerHTML = '<div class="sp-grid">' +
    '<div class="hl"><small>다운로드</small><b>' + mbps(rec.down) + '</b><span>Mbps</span></div>' +
    '<div class="hl"><small>업로드</small><b>' + mbps(rec.up) + '</b><span>Mbps</span></div>' +
    '<div><small>핑(응답 속도)</small><b>' + ms(rec.ping) + '</b><span>ms</span></div>' +
    '<div><small>지터(흔들림)</small><b>' + ms(rec.jitter) + '</b><span>ms</span></div></div>' +
    '<p class="small">' + NAMES[rec.type] + '로 측정' + where + ' · 이번 측정에 쓴 데이터 약 ' + (rec.mb >= 10 ? Math.round(rec.mb) : rec.mb.toFixed(1)) + 'MB</p>' + cmp;
  $('result').hidden = false;
}

function renderHistory() {
  const list = load();
  const box = $('hist');
  if (!list.length) {
    box.innerHTML = '<p class="small">아직 기록이 없어요. 측정하면 이 기기에만 저장되고, 와이파이와 셀룰러를 나눠 비교해 드려요.</p>';
    $('clear').hidden = true;
    return;
  }
  const sum = ['wifi', 'cell'].map((t) => {
    const a = list.filter((r) => r.type === t);
    if (!a.length) return '<div><small>' + NAMES[t] + '</small><b>-</b><span>기록 없음</span></div>';
    const avgD = a.reduce((s, r) => s + (r.down || 0), 0) / a.length;
    const withUp = a.filter((r) => r.up);
    const avgU = withUp.length ? withUp.reduce((s, r) => s + r.up, 0) / withUp.length : null;
    const avgP = a.reduce((s, r) => s + (r.ping || 0), 0) / a.length;
    return '<div><small>' + NAMES[t] + ' 평균 (' + a.length + '번)</small><b>' + mbps(avgD) + '</b><span>Mbps 다운 · ' + mbps(avgU) + ' 업 · 핑 ' + ms(avgP) + 'ms</span></div>';
  }).join('');
  const rows = list.slice(0, 15).map((r) => {
    const d = new Date(r.t);
    const when = (d.getMonth() + 1) + '/' + d.getDate() + ' ' + String(d.getHours()).padStart(2, '0') + ':' + String(d.getMinutes()).padStart(2, '0');
    return '<tr><td><span class="sp-tag ' + esc(r.type) + '">' + (NAMES[r.type] || '-') + '</span></td><td>' + when + '</td><td>' + mbps(r.down) +
      '</td><td>' + mbps(r.up) + '</td><td>' + ms(r.ping) + '</td></tr>';
  }).join('');
  box.innerHTML = '<div class="sp-sum">' + sum + '</div>' +
    '<table class="sp-table"><thead><tr><th>연결</th><th>언제</th><th>다운<br><small>Mbps</small></th><th>업<br><small>Mbps</small></th><th>핑<br><small>ms</small></th></tr></thead><tbody>' +
    rows + '</tbody></table>';
  $('clear').hidden = false;
}

function finishUi() {
  test = null;
  $('go').textContent = '다시 측정';
  $('go').classList.remove('stop');
  document.querySelectorAll('input[name="net"]').forEach((r) => { r.disabled = false; });
}

async function start() {
  if (test) { test.cancel(); return; }
  const type = netType();
  $('result').hidden = true;
  $('go').textContent = '멈추기';
  $('go').classList.add('stop');
  document.querySelectorAll('input[name="net"]').forEach((r) => { r.disabled = true; });
  setLive(null, '서버 연결 중…', 0.02);
  // 진행 막대: 핑 0~10%, 다운로드 10~58%, 업로드 58~100%
  let base = 0;
  let span = 0.1;
  let label = '';
  const ui = {
    ping: (p, f) => { $('phase').textContent = '응답 속도(핑) ' + ms(p) + 'ms'; $('bar').style.width = Math.max(2, (base + span * f) * 100) + '%'; },
    speed: (bps, f) => setLive(bps, label, base + span * Math.min(1, f)),
  };
  const me = new Test(type, ui);
  test = me;
  const t0 = Date.now();
  try {
    const metaP = me.meta();
    $('phase').textContent = '응답 속도(핑) 재는 중';
    const p = await me.ping();
    base = 0.1; span = 0.48; label = '다운로드 재는 중';
    setLive(0, label);
    const down = await me.download();
    base = 0.58; span = 0.42; label = '업로드 재는 중';
    setLive(0, label);
    const up = await me.upload();
    const meta = await metaP;
    finishUi();
    if (!down && !up) {
      setLive(null, '측정하지 못했어요', 0);
      $('result').innerHTML = '<p class="warn">측정 서버에 연결하지 못했어요. 인터넷 연결을 확인하고 다시 눌러 주세요. 광고 차단·보안 앱이 막고 있을 수도 있어요.</p>';
      $('result').hidden = false;
      return;
    }
    const rec = {
      t: Date.now(), type, v: 2,
      down: down || 0, up: up || null,
      ping: p.ping || 0, jitter: p.jitter || 0,
      mb: (me.down + me.up) / MB,
      sec: Math.round((Date.now() - t0) / 1000),
      server: meta && meta.city ? meta.city : '',
    };
    setLive(rec.down, '측정 완료', 1);
    const list = load();
    list.unshift(rec);
    save(list);
    showResult(rec);
    if (!up) {
      $('result').insertAdjacentHTML('beforeend', '<p class="warn">이번에는 업로드 속도를 재지 못했어요. 다운로드와 핑은 정상으로 재졌어요. 잠시 뒤 다시 측정해 보세요.</p>' +
        (me.errors.length ? '<details class="small"><summary>자세한 정보</summary><p>' + esc(me.errors.slice(0, 5).join(' / ')) + '</p></details>' : ''));
    }
    renderHistory();
  } catch (e) {
    finishUi();
    if (e instanceof Cancelled) setLive(null, '측정을 멈췄어요', 0);
    else {
      setLive(null, '측정하지 못했어요', 0);
      $('result').innerHTML = '<p class="warn">측정 중 문제가 생겼어요. 다시 눌러 주세요.</p>';
      $('result').hidden = false;
    }
  }
}

function init() {
  const go = $('go');
  if (!go) return;
  const list = load();
  const last = list.length ? list[0].type : null;
  if (last) { const r = document.querySelector('input[name="net"][value="' + last + '"]'); if (r) r.checked = true; }
  const syncWarn = () => { $('cellwarn').hidden = netType() !== 'cell'; };
  document.querySelectorAll('input[name="net"]').forEach((r) => r.addEventListener('change', syncWarn));
  syncWarn();
  go.addEventListener('click', start);
  $('clear').addEventListener('click', () => {
    if (!confirm('이 기기에 저장된 속도 측정 기록을 모두 지울까요?')) return;
    try { localStorage.removeItem(KEY); } catch (e) { /* 무시 */ }
    renderHistory();
  });
  renderHistory();
}

init();
