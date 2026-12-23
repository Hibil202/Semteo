/* 셈터 화면 동작 */
(function () {
  'use strict';
  var C = window.SemCalc;
  function $(id) { return document.getElementById(id); }
  function money(id) { var el = $(id); return el ? parseFloat(String(el.value).replace(/[^0-9.\-]/g, '')) : NaN; }
  function val(id) { var el = $(id); return el ? el.value : ''; }
  function checked(name) { var el = document.querySelector('input[name="' + name + '"]:checked'); return el ? el.value : ''; }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function rows(list) {
    return '<dl class="res">' + list.map(function (r) {
      return '<div class="' + (r[2] ? 'hl' : '') + '"><dt>' + esc(r[0]) + '</dt><dd>' + esc(r[1]) + '</dd></div>';
    }).join('') + '</dl>';
  }
  function show(html) { var o = $('result'); if (o) { o.innerHTML = html; o.hidden = false; } }
  function msg(t) { show('<p class="note">' + esc(t) + '</p>'); }
  function today() {
    var d = new Date();
    return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
  }

  /* 금액 입력칸: 쉼표 자동 + 한글 단위 표시 */
  function bindMoney() {
    Array.prototype.forEach.call(document.querySelectorAll('input.money'), function (el) {
      var hint = document.createElement('span'); hint.className = 'hint';
      el.parentNode.appendChild(hint);
      function fmt() {
        var raw = String(el.value).replace(/[^0-9]/g, '');
        el.value = raw ? (+raw).toLocaleString('ko-KR') : '';
        hint.textContent = raw ? C.korMoney(+raw) : '';
      }
      el.addEventListener('input', fmt); fmt();
    });
  }

  var H = {};

  function tooLong() { return money('months') > C.MAX_MONTHS; }
  var LONG_MSG = '기간은 ' + C.MAX_MONTHS + '개월(' + C.MAX_MONTHS / 12 + '년)까지 계산할 수 있어요.';

  H.loan = function () {
    if (tooLong()) return msg(LONG_MSG);
    var r = C.loan(money('amount'), money('rate'), money('months'), checked('method'));
    if (!r) return msg('대출 금액, 금리, 기간을 입력해 주세요.');
    var method = checked('method');
    var first = method === 'principal' ? '첫 달 상환액' : method === 'bullet' ? '매달 이자' : '매달 상환액';
    var html = rows([
      [first, C.won(r.firstPayment), true],
      ['총 이자', C.won(r.totalInterest)],
      ['총 상환액', C.won(r.totalPayment)]
    ]);
    var lim = r.rows.length > 12 ? 12 : r.rows.length;
    html += '<table class="sched"><thead><tr><th>회차</th><th>상환액</th><th>원금</th><th>이자</th><th>잔액</th></tr></thead><tbody>';
    r.rows.forEach(function (x, i) {
      html += '<tr' + (i >= lim ? ' class="more" hidden' : '') + '><td>' + x.no + '</td><td>' + C.num(Math.round(x.payment), 0) +
        '</td><td>' + C.num(Math.round(x.principal), 0) + '</td><td>' + C.num(Math.round(x.interest), 0) + '</td><td>' + C.num(Math.round(x.balance), 0) + '</td></tr>';
    });
    html += '</tbody></table>';
    if (r.rows.length > lim) html += '<button type="button" class="btn-sub" id="showall">전체 ' + r.rows.length + '회차 보기</button>';
    show(html);
    var b = $('showall');
    if (b) b.onclick = function () { Array.prototype.forEach.call(document.querySelectorAll('tr.more'), function (t) { t.hidden = false; }); b.remove(); };
  };

  function taxRate() { var t = checked('tax'); return t === 'custom' ? money('taxcustom') : +t; }

  H.deposit = function () {
    if (tooLong()) return msg(LONG_MSG);
    var r = C.deposit(money('amount'), money('rate'), money('months'), checked('ctype') === 'compound', taxRate());
    if (!r) return msg('예치 금액, 금리, 기간을 입력해 주세요.');
    show(rows([
      ['만기 수령액 (세후)', C.won(r.total), true],
      ['원금', C.won(r.principal)],
      ['세전 이자', C.won(r.gross)],
      ['이자 과세', '-' + C.won(r.tax)],
      ['세후 이자', C.won(r.net)]
    ]));
  };

  H.savings = function () {
    if (tooLong()) return msg(LONG_MSG);
    var r = C.savings(money('amount'), money('rate'), money('months'), checked('ctype') === 'compound', taxRate());
    if (!r) return msg('월 납입액, 금리, 기간을 입력해 주세요.');
    show(rows([
      ['만기 수령액 (세후)', C.won(r.total), true],
      ['원금 합계', C.won(r.principal)],
      ['세전 이자', C.won(r.gross)],
      ['이자 과세', '-' + C.won(r.tax)],
      ['세후 이자', C.won(r.net)]
    ]));
  };

  H.severance = function () {
    var r = C.severance(val('start'), val('last'), money('wage3'), money('bonus'), money('leave'));
    if (!r) return msg('입사일, 마지막 근무일, 3개월 임금 총액을 입력해 주세요.');
    var html = rows([
      ['예상 퇴직금 (세전)', C.won(r.severance), true],
      ['재직일수', C.num(r.workDays, 0) + '일'],
      ['1일 평균임금', C.won(r.avgDaily)],
      ['평균임금 산정기간', C.fmtDate(r.periodFrom) + ' ~ ' + C.fmtDate(r.periodTo) + ' (' + r.periodDays + '일)']
    ]);
    if (!r.eligible) html = '<p class="warn">재직기간이 1년(365일) 미만이면 법정 퇴직금 지급 대상이 아니에요. 아래 금액은 참고용이에요.</p>' + html;
    show(html);
  };

  H.age = function () {
    var r = C.age(val('birth'), val('base'));
    if (!r) return msg('생년월일과 기준일을 확인해 주세요.');
    show(rows([
      ['만 나이', r.man + '세' + (r.isBirthday ? ' (오늘 생일이에요!)' : ''), true],
      ['연 나이', r.yearAge + '세'],
      ['세는 나이 (예전 방식)', r.koreanAge + '세'],
      ['태어난 지', C.num(r.daysLived, 0) + '일째'],
      ['다음 생일', C.fmtDate(r.nextBirthday) + ' · ' + r.daysToNext + '일 남음']
    ]));
  };

  H.dday = function () {
    var inc = $('inc') && $('inc').checked;
    var out = [];
    var d = C.dateDiff(val('from'), val('to'), inc);
    if (d) {
      var label = d.days === 0 ? 'D-Day' : d.days > 0 ? 'D-' + d.days : 'D+' + Math.abs(d.days);
      out.push(['두 날짜 사이', C.num(d.days, 0) + '일 (' + label + ')', true]);
      out.push(['주 단위', d.weeks + '주 ' + d.restDays + '일']);
    }
    var n = money('ndays');
    if (!isNaN(n)) {
      var a = C.dateAdd(val('from'), n, inc);
      if (a) out.push([n + '일 ' + (n >= 0 ? '후' : '전'), C.fmtDate(a), !d]);
      else if (val('from')) out.push([C.num(n, 0) + '일 ' + (n >= 0 ? '후' : '전'), '날짜 범위를 벗어났어요', !d]);
    }
    if (!out.length) return msg('날짜를 입력해 주세요.');
    show(rows(out));
  };

  H.text = function () {
    var r = C.textCount(val('text'));
    show(rows([
      ['공백 포함', C.num(r.withSpace, 0) + '자', true],
      ['공백 제외', C.num(r.withoutSpace, 0) + '자', true],
      ['단어 수', C.num(r.words, 0) + '개'],
      ['줄 수', C.num(r.lines, 0) + '줄'],
      ['바이트 (한글 2바이트 기준)', C.num(r.bytesKr, 0) + 'byte'],
      ['바이트 (UTF-8, 한글 3바이트)', C.num(r.bytesUtf8, 0) + 'byte']
    ]));
  };

  H.pyeong = function (src) {
    var m2 = $('m2'), py = $('py');
    if (src === 'py') { var p = parseFloat(py.value); m2.value = isNaN(p) ? '' : (+C.pyeongToM2(p).toFixed(2)); }
    else { var m = parseFloat(m2.value); py.value = isNaN(m) ? '' : (+C.m2ToPyeong(m).toFixed(2)); }
    var mv = parseFloat(m2.value), pv = parseFloat(py.value);
    if (isNaN(mv)) return msg('면적을 입력해 주세요.');
    show(rows([['제곱미터', C.num(mv, 2) + '㎡', true], ['평', C.num(pv, 2) + '평', true]]));
  };

  H.percent = function () {
    var out = [];
    var a1 = money('p1a'), b1 = money('p1b'); if (!isNaN(a1) && !isNaN(b1)) out.push([C.num(a1) + '의 ' + C.num(b1) + '%', C.num(C.pctOf(a1, b1), 4), true]);
    var a2 = money('p2a'), b2 = money('p2b'); if (!isNaN(a2) && !isNaN(b2)) out.push([C.num(a2) + '은(는) ' + C.num(b2) + '의', C.num(C.pctRatio(a2, b2), 4) + '%', true]);
    var a3 = money('p3a'), b3 = money('p3b');
    if (!isNaN(a3) && !isNaN(b3)) { var c = C.pctChange(a3, b3); out.push([C.num(a3) + ' → ' + C.num(b3), c === null ? '계산 불가' : (c >= 0 ? '+' : '') + C.num(c, 4) + '% ' + (c >= 0 ? '증가' : '감소'), true]); }
    var a4 = money('p4a'), b4 = money('p4b');
    if (!isNaN(a4) && !isNaN(b4)) { out.push([C.num(a4) + '에서 ' + C.num(b4) + '% 올리면', C.num(C.pctApply(a4, b4, true), 4)]); out.push([C.num(a4) + '에서 ' + C.num(b4) + '% 내리면', C.num(C.pctApply(a4, b4, false), 4)]); }
    if (!out.length) return msg('계산할 칸에 숫자를 넣어 주세요.');
    show(rows(out));
  };

  H.vat = function () {
    var mode = checked('vmode'), a = money('amount');
    if (isNaN(a)) return msg('금액을 입력해 주세요.');
    var r = mode === 'total' ? C.vatFromTotal(a) : C.vatFromSupply(a);
    show(rows([['합계 금액', C.won(r.total), true], ['공급가액', C.won(r.supply)], ['부가세 (10%)', C.won(r.vat)]]));
  };

  H.wage = function () {
    var mode = checked('wmode'), a = money('amount'), w = money('weekly');
    var r = mode === 'monthly' ? C.monthlyToHourly(a, w) : C.hourlyToMonthly(a, w);
    if (!r) return msg('금액과 주 근로시간을 입력해 주세요.');
    var base = [['월 환산 근로시간', r.hours + '시간 (주휴 ' + C.num(r.holiday, 2) + '시간 포함)']];
    if (mode === 'monthly') show(rows([['환산 시급', C.won(r.hourly), true]].concat(base)));
    else show(rows([['월급 (세전)', C.won(r.monthly), true], ['연봉 환산 (세전)', C.won(r.yearly)], ['주휴수당 (1주)', C.won(r.weeklyHolidayPay)]].concat(base)));
  };

  H.holiday = function () {
    var h = money('amount'), w;
    if (checked('hmode') === 'days') w = money('days') * money('hours'); else w = money('weekly');
    var r = C.weeklyHoliday(h, w);
    if (!r) return msg('시급과 근로시간을 입력해 주세요.');
    var out = [];
    if (!r.eligible) out.push(['주휴수당', '대상 아님 (주 15시간 미만)', true]);
    else {
      out.push(['1주 주휴수당', C.won(r.weeklyPay), true]);
      out.push(['한 달 주휴수당 (평균 4.345주)', C.won(r.monthlyPay)]);
      out.push(['주휴시간', C.num(r.holidayHours, 2) + '시간']);
    }
    out.push(['1주 급여 (주휴 포함)', C.won(r.weeklyTotal)]);
    out.push(['한 달 급여 (주휴 포함, 세전)', C.won(r.monthlyTotal) + ' (월 ' + r.monthlyHours + '시간)']);
    var html = rows(out);
    var yr = new Date().getFullYear(), mw = C.MIN_WAGE[yr], mw2 = C.MIN_WAGE[yr + 1];
    if (mw && h < mw) html = '<p class="warn">' + yr + '년 최저시급(' + C.won(mw) + ')보다 낮아요. 수습 등 예외가 아니라면 최저시급 이상 받아야 해요.</p>' + html;
    else if (mw2 && h < mw2) html += '<p class="note">' + (yr + 1) + '년 1월 1일부터 최저시급은 ' + C.won(mw2) + '이에요.</p>';
    show(html);
  };

  H.leave = function () {
    var r = C.annualLeave(val('hire'), val('base'));
    if (!r) return msg('입사일과 기준일을 확인해 주세요. 기준일은 입사일보다 뒤여야 해요.');
    var out = [];
    if (r.firstYear) {
      out.push(['지금까지 생긴 연차', r.current + '일', true]);
      out.push(['근속', C.num(r.serviceDays, 0) + '일째 (1년 미만)']);
      out.push(['다음 연차 생기는 날', C.fmtDate(r.nextDate) + ' · ' + r.nextDays + '일']);
    } else {
      out.push(['올해 연차', r.current + '일', true]);
      out.push(['근속', r.years + '년 (' + C.num(r.serviceDays, 0) + '일째)']);
      out.push(['쓸 수 있는 기간', C.fmtDate(r.periodFrom) + ' ~ ' + C.fmtDate(r.periodTo)]);
      out.push(['다음 연차', C.fmtDate(r.nextDate) + ' · ' + r.nextDays + '일']);
    }
    var pay = money('dailypay'), unused = money('unused');
    if (pay > 0 && unused > 0) out.push(['미사용 연차수당 (세전)', C.won(pay * unused), true]);
    var html = rows(out);
    html += '<table class="sched"><thead><tr><th>근속</th><th>생기는 날</th><th>연차</th></tr></thead><tbody>';
    r.table.slice(0, 11).forEach(function (x, i) {
      html += '<tr' + (i >= 5 ? ' class="more" hidden' : '') + '><td>' + x.year + '년</td><td>' + x.date.y + '.' + x.date.m + '.' + x.date.d + '</td><td>' + x.days + '일</td></tr>';
    });
    html += '<tr class="more" hidden><td>21년 이상</td><td>' + r.table[20].date.y + '.' + r.table[20].date.m + '.' + r.table[20].date.d + '~</td><td>25일</td></tr>';
    html += '</tbody></table><button type="button" class="btn-sub" id="showall">근속 21년까지 보기</button>';
    show(html);
    var b = $('showall');
    if (b) b.onclick = function () { Array.prototype.forEach.call(document.querySelectorAll('tr.more'), function (t) { t.hidden = false; }); b.remove(); };
  };

  H.unemp = function () {
    var r = C.unemployment(val('last'), money('wage3'), +val('insured'), $('senior') && $('senior').checked, money('dhours'));
    if (!r) return msg('마지막 근무일과 퇴직 전 3개월 임금을 입력해 주세요.');
    if (r.unsupported) return msg(r.year + '년 이직은 이 계산기에서 지원하지 않아요. 2025~2027년 이직일 기준으로 계산합니다.');
    var why = r.applied === 'floor' ? '하한액 적용' : r.applied === 'cap' ? '상한액 적용' : '평균임금의 60%';
    var html = rows([
      ['1일 구직급여', C.won(r.daily) + ' (' + why + ')', true],
      ['받는 기간', r.days + '일', true],
      ['총 예상 수령액', C.won(r.total), true],
      ['4주(28일)마다 받는 돈', C.won(r.per28)],
      ['1일 평균임금', C.won(r.baseDaily)],
      [r.year + '년 이직일 기준 하한 · 상한', C.won(r.floor) + ' · ' + C.won(r.cap) + (r.floorOverCap ? ' (하한이 더 높음)' : '')]
    ]);
    if (r.future) html = '<p class="warn">' + r.year + '년 최저임금과 상한액은 아직 정해지지 않아 2027년 기준(하한 ' + C.won(r.floor) + ')으로 계산했어요. 확정되면 이 계산기도 고칠게요.</p>' + html;
    else if (!r.confirmed && r.floorOverCap) html = '<p class="warn">2027년은 최저시급 10,700원 기준 하한액(' + C.won(r.floor) + ')이 현행 상한액(' + C.won(r.cap) + ')보다 높아, 고용보험법 제46조 제2항에 따라 하한액으로 계산했어요. 상한액 연동 개정안(하한의 103%)이 공포되면 평균임금이 높은 분은 더 받을 수 있어요(2026. 12. 22 기준 공포 전).</p>' + html;
    else if (!r.confirmed) html = '<p class="warn">' + r.year + '년 상한액은 아직 확정 전이어서 현행 상한액 ' + C.won(r.cap) + ' 기준으로 계산했어요. 개정되면 평균임금이 높은 분은 더 받을 수 있어요.</p>' + html;
    show(html);
  };

  H.yeartax = function () {
    var o = {};
    ['salary', 'paid', 'pension', 'health', 'credit', 'debit', 'pensionSave', 'rent', 'insurance', 'medical', 'edu', 'donation'].forEach(function (k) { o[k] = money(k); });
    o.people = money('people'); o.kids = money('kids'); o.childCredit = money('childCredit');
    var r = C.yearEndTax(o);
    if (!r) return msg('총급여를 입력해 주세요.');
    var out = [];
    if (r.paid > 0) {
      out.push([r.refundTotal >= 0 ? '예상 환급액 (지방세 포함)' : '예상 추가 납부액 (지방세 포함)', C.won(Math.abs(r.refundTotal)), true]);
    }
    out.push(['결정세액 (소득세)', C.won(r.determined), r.paid > 0 ? false : true]);
    out.push(['지방소득세 (10%)', C.won(r.localTax)]);
    if (r.paid > 0) out.push(['이미 낸 소득세', C.won(r.paid)]);
    out.push(['과세표준', C.won(r.result.base)]);
    out.push(['산출세액', C.won(r.result.calcTax)]);
    out.push(['세액공제 합계', C.won(Math.min(r.result.credits, r.result.calcTax))]);
    out.push(['신용카드 등 소득공제', C.won(r.card.value) + (r.card.raw > r.card.limit ? ' (한도)' : '')]);
    out.push(['실효세율', C.num(r.effectiveRate, 2) + '%']);
    out.push(['적용 방식', r.result.special ? '특별공제 (보험료·의료비 등)' : '표준세액공제 13만 원']);
    var html = rows(out);
    if (!(r.paid > 0)) html += '<p class="note">이미 낸 소득세(원천징수 합계)를 넣으면 환급액이 나와요.</p>';
    show(html);
  };

  function run() {
    var form = document.querySelector('form.calc');
    if (!form) return;
    var tool = form.getAttribute('data-tool');
    Array.prototype.forEach.call(form.querySelectorAll('input[type=date][data-today]'), function (el) { if (!el.value) el.value = today(); });
    bindMoney();
    var fn = H[tool];
    if (!fn) return;
    form.addEventListener('submit', function (e) { e.preventDefault(); fn(); });
    if (tool === 'pyeong') {
      $('m2').addEventListener('input', function () { fn('m2'); });
      $('py').addEventListener('input', function () { fn('py'); });
    } else {
      form.addEventListener('input', function () { fn(); });
      form.addEventListener('change', function () { fn(); });
    }
    var taxSel = form.querySelectorAll('input[name=tax]');
    Array.prototype.forEach.call(taxSel, function (el) {
      el.addEventListener('change', function () { var c = $('taxcustom'); if (c) c.disabled = checked('tax') !== 'custom'; });
    });
    var est = $('estimate');
    if (est) est.onclick = function () {
      var e = C.insuranceEstimate(money('salary'));
      $('pension').value = e.pension; $('health').value = e.health;
      ['pension', 'health'].forEach(function (k) { $(k).dispatchEvent(new Event('input', { bubbles: true })); });
    };
    var hm = form.querySelectorAll('input[name=hmode]');
    function hmSync() { var d = checked('hmode') === 'days'; ['days', 'hours'].forEach(function (k) { if ($(k)) $(k).disabled = !d; }); if ($('weekly')) $('weekly').disabled = d; }
    Array.prototype.forEach.call(hm, function (el) { el.addEventListener('change', hmSync); });
    if (hm.length) hmSync();
    // 하루 근무시간 빠른 선택 칩(8·6·4시간): 누르면 #dhours 값을 바꾸고 바로 계산, 직접 입력하면 활성 칩도 따라 바뀜
    var hchips = form.querySelectorAll('.hchip');
    if (hchips.length) {
      var dh = $('dhours');
      var syncH = function () {
        var cur = dh ? money('dhours') : NaN;
        Array.prototype.forEach.call(hchips, function (b) {
          var on = !isNaN(cur) && Math.abs(+b.getAttribute('data-h') - cur) < 1e-9;
          b.classList.toggle('on', on);
          b.setAttribute('aria-pressed', on ? 'true' : 'false');
        });
      };
      Array.prototype.forEach.call(hchips, function (b) {
        b.addEventListener('click', function () {
          if (!dh) return;
          dh.value = b.getAttribute('data-h');
          syncH();
          fn();
        });
      });
      if (dh) dh.addEventListener('input', syncH);
      syncH();
    }
    fn();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', run); else run();
})();
