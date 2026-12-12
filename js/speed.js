// 셈터 인터넷 속도 측정: Cloudflare 공개 측정 서버(speed.cloudflare.com)와 @cloudflare/speedtest 사용
// 측정 기록은 이 기기의 브라우저(localStorage)에만 저장하고, 결과를 어디에도 보내지 않음(logAimApiUrl: null)
import SpeedTestEngine from './vendor/cf-speedtest.js';

const $ = (id) => document.getElementById(id);
const KEY = 'semteo-speed-v1';
const MAX_KEEP = 50;

const L = (n) => ({ type: 'latency', numPackets: n });
const D = (bytes, count, extra) => Object.assign({ type: 'download', bytes, count }, extra || {});
const U = (bytes, count) => ({ type: 'upload', bytes, count });

// 셀룰러는 데이터를 아끼려고 큰 파일 단계를 줄임 (최대 약 70MB)
const PLANS = {
  wifi: [L(2), D(1e5, 1, { bypassMinDuration: true }), L(20), D(1e5, 9), L(2), D(1e6, 8), L(2), U(1e5, 8), L(2), U(1e6, 6),
    L(2), D(1e7, 6), L(2), U(1e7, 4), L(2), D(25e6, 4), L(2), U(25e6, 4)],
  cell: [L(2), D(1e5, 1, { bypassMinDuration: true }), L(20), D(1e5, 9), L(2), D(1e6, 8), L(2), U(1e5, 8), L(2), U(1e6, 6),
    L(2), D(1e7, 3), L(2), U(1e7, 2)],
};
const NAMES = { wifi: '와이파이', cell: '셀룰러' };
const GRADE = { great: '아주 좋음', good: '좋음', average: '보통', poor: '아쉬움', bad: '나쁨' };
const USE = { streaming: '영상 보기', gaming: '게임', rtc: '화상 통화' };

const mbps = (bps) => {
  if (bps == null || !isFinite(bps)) return '-';
  const v = bps / 1e6;
  return v >= 100 ? Math.round(v).toLocaleString('ko-KR') : v.toFixed(1);
};
const ms = (v) => (v == null || !isFinite(v) ? '-' : Math.round(v).toLocaleString('ko-KR'));
const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

function load() {
  try { const a = JSON.parse(localStorage.getItem(KEY) || '[]'); return Array.isArray(a) ? a : []; } catch (e) { return []; }
}
function save(list) {
  try { localStorage.setItem(KEY, JSON.stringify(list.slice(0, MAX_KEEP))); } catch (e) { /* 저장 불가(사생활 보호 모드 등) */ }
}

function netType() {
  const r = document.querySelector('input[name="net"]:checked');
  return r ? r.value : 'wifi';
}

let engine = null;
let running = false;

function setLive(bps, label, frac) {
  $('live').textContent = bps == null ? '0' : mbps(bps);
  if (label) $('phase').textContent = label;
  if (frac != null) $('bar').style.width = Math.max(2, Math.min(100, frac * 100)) + '%';
}

function lastPoint(points) {
  return points && points.length ? points[points.length - 1].bps : null;
}

function usedMB(results) {
  let b = 0;
  (results.getDownloadBandwidthPoints() || []).forEach((p) => { b += p.bytes || 0; });
  (results.getUploadBandwidthPoints() || []).forEach((p) => { b += p.bytes || 0; });
  return b / 1e6;
}

function showResult(rec, scores) {
  const uses = scores ? Object.keys(USE).filter((k) => scores[k]).map((k) =>
    '<span class="sp-chip">' + USE[k] + ' <b>' + (GRADE[scores[k].classificationName] || '-') + '</b></span>').join('') : '';
  const prev = load().filter((r) => r.type === rec.type && r.t !== rec.t);
  let cmp = '';
  if (prev.length) {
    const avg = prev.reduce((s, r) => s + (r.down || 0), 0) / prev.length;
    const diff = avg ? Math.round((rec.down / avg - 1) * 100) : 0;
    cmp = '<p class="small">지난 ' + NAMES[rec.type] + ' 기록 ' + prev.length + '번의 평균 다운로드는 ' + mbps(avg) + 'Mbps예요. 이번이 ' +
      (diff >= 0 ? diff + '% 빨라요.' : Math.abs(diff) + '% 느려요.') + '</p>';
  }
  $('result').innerHTML = '<div class="sp-grid">' +
    '<div class="hl"><small>다운로드</small><b>' + mbps(rec.down) + '</b><span>Mbps</span></div>' +
    '<div class="hl"><small>업로드</small><b>' + mbps(rec.up) + '</b><span>Mbps</span></div>' +
    '<div><small>핑(응답 속도)</small><b>' + ms(rec.ping) + '</b><span>ms</span></div>' +
    '<div><small>지터(흔들림)</small><b>' + ms(rec.jitter) + '</b><span>ms</span></div></div>' +
    (uses ? '<div class="sp-uses">' + uses + '</div>' : '') +
    '<p class="small">' + NAMES[rec.type] + '로 측정 · 이번 측정에 쓴 데이터 약 ' + (rec.mb >= 10 ? Math.round(rec.mb) : rec.mb.toFixed(1)) + 'MB</p>' + cmp;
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
  running = false;
  $('go').textContent = '다시 측정';
  $('go').classList.remove('stop');
  document.querySelectorAll('input[name="net"]').forEach((r) => { r.disabled = false; });
}

function start() {
  if (running) {
    if (engine) engine.pause();
    engine = null;
    finishUi();
    setLive(null, '측정을 멈췄어요', 0);
    return;
  }
  const type = netType();
  const plan = PLANS[type];
  running = true;
  $('result').hidden = true;
  $('go').textContent = '멈추기';
  $('go').classList.add('stop');
  document.querySelectorAll('input[name="net"]').forEach((r) => { r.disabled = true; });
  setLive(null, '서버 연결 중…', 0.02);
  const errors = [];
  const t0 = Date.now();
  const me = new SpeedTestEngine({
    autoStart: false,
    measurements: plan,
    logAimApiUrl: null,
    logMeasurementApiUrl: null,
    abortRequestDuration: 10000, // 한 요청이 10초 넘게 멈추면 건너뜀
    abortTestDuration: type === 'cell' ? 45000 : 60000,
  });
  engine = me;
  let phaseType = 'latency';
  me.onPhaseChange = ({ measurementId, measurement }) => {
    if (engine !== me) return;
    phaseType = measurement.type;
    const label = measurement.type === 'download' ? '다운로드 재는 중' : measurement.type === 'upload' ? '업로드 재는 중' : '응답 속도(핑) 재는 중';
    $('phase').textContent = label;
    $('bar').style.width = Math.max(2, (measurementId / plan.length) * 100) + '%';
  };
  me.onResultsChange = ({ type: mt }) => {
    if (engine !== me) return;
    const r = me.results;
    if (mt === 'download') setLive(lastPoint(r.getDownloadBandwidthPoints()));
    else if (mt === 'upload') setLive(lastPoint(r.getUploadBandwidthPoints()));
    else if (mt === 'latency' && phaseType === 'latency') {
      const p = r.getUnloadedLatency();
      if (p != null) $('phase').textContent = '응답 속도(핑) ' + ms(p) + 'ms';
    }
  };
  me.onError = (msg, status) => { errors.push(String(msg) + (status ? ' (' + status + ')' : '')); };
  me.onFinish = (results) => {
    if (engine !== me) return;
    engine = null;
    finishUi();
    const down = results.getDownloadBandwidth();
    const up = results.getUploadBandwidth();
    if (!down && !up) {
      setLive(null, '측정하지 못했어요', 0);
      $('result').innerHTML = '<p class="warn">측정 서버에 연결하지 못했어요. 인터넷 연결을 확인하고 다시 눌러 주세요. 광고 차단·보안 앱이 막고 있을 수도 있어요.</p>';
      $('result').hidden = false;
      return;
    }
    const rec = {
      t: Date.now(), type,
      down: down || 0, up: up || null,
      ping: results.getUnloadedLatency() || 0,
      jitter: results.getUnloadedJitter() || 0,
      mb: usedMB(results),
      sec: Math.round((Date.now() - t0) / 1000),
    };
    let scores = null;
    try { scores = results.getScores(); } catch (e) { scores = null; }
    setLive(rec.down, '측정 완료', 1);
    const list = load();
    list.unshift(rec);
    save(list);
    showResult(rec, scores);
    if (!up) {
      $('result').insertAdjacentHTML('beforeend', '<p class="warn">이번에는 업로드 속도를 재지 못했어요. 다운로드와 핑은 정상으로 재졌어요. 잠시 뒤 다시 측정해 보세요.</p>' +
        (errors.length ? '<details class="small"><summary>자세한 정보</summary><p>' + esc(errors.slice(0, 5).join(' / ')) + '</p></details>' : ''));
    }
    renderHistory();
  };
  me.play();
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
