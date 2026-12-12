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

  H.loan = function () {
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
    fn();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', run); else run();
})();
