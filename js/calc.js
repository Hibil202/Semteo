/* 셈터 계산 로직 (화면과 분리된 순수 함수) */
(function (root) {
  'use strict';
  var C = {};

  /* ---------- 날짜 도우미 (현지 시간 기준, 일 단위) ---------- */
  function ymd(y, m, d) { return Date.UTC(y, m - 1, d) / 86400000; }
  function parseDate(s) {
    var p = String(s || '').split('-');
    if (p.length !== 3) return null;
    var y = +p[0], m = +p[1], d = +p[2];
    if (!y || !m || !d) return null;
    var t = new Date(Date.UTC(y, m - 1, d));
    if (t.getUTCFullYear() !== y || t.getUTCMonth() !== m - 1 || t.getUTCDate() !== d) return null;
    return { y: y, m: m, d: d, n: ymd(y, m, d) };
  }
  function fromDayNumber(n) {
    var t = new Date(n * 86400000);
    return { y: t.getUTCFullYear(), m: t.getUTCMonth() + 1, d: t.getUTCDate(), n: n };
  }
  function fmtDate(o) {
    var w = ['일', '월', '화', '수', '목', '금', '토'][new Date(o.n * 86400000).getUTCDay()];
    return o.y + '년 ' + o.m + '월 ' + o.d + '일 (' + w + ')';
  }
  function isLeap(y) { return (y % 4 === 0 && y % 100 !== 0) || y % 400 === 0; }
  function daysInMonth(y, m) { return new Date(Date.UTC(y, m, 0)).getUTCDate(); }
  /* m개월 전/후 같은 날짜 (해당 날짜가 없으면 그 달 말일) */
  function addMonths(o, k) {
    var total = o.y * 12 + (o.m - 1) + k;
    var y = Math.floor(total / 12), m = total % 12 + 1;
    var d = Math.min(o.d, daysInMonth(y, m));
    return { y: y, m: m, d: d, n: ymd(y, m, d) };
  }
  C.parseDate = parseDate; C.fromDayNumber = fromDayNumber; C.fmtDate = fmtDate;
  C.addMonths = addMonths; C.isLeap = isLeap;

  /* ---------- 1. 대출 이자 ---------- */
  /* method: 'equal'(원리금균등) | 'principal'(원금균등) | 'bullet'(만기일시) */
  C.loan = function (principal, annualRatePct, months, method) {
    var P = +principal, r = (+annualRatePct) / 100 / 12, n = Math.round(+months);
    if (!(P > 0) || !(n > 0) || !(r >= 0)) return null;
    var rows = [], bal = P, totalInt = 0, i, pay, intr, prin;
    for (i = 1; i <= n; i++) {
      intr = bal * r;
      if (method === 'principal') {
        prin = P / n;
      } else if (method === 'bullet') {
        prin = i === n ? bal : 0;
      } else {
        pay = r === 0 ? P / n : P * r * Math.pow(1 + r, n) / (Math.pow(1 + r, n) - 1);
        prin = pay - intr;
      }
      if (i === n) prin = bal;
      bal -= prin;
      if (Math.abs(bal) < 1e-6) bal = 0;
      totalInt += intr;
      rows.push({ no: i, payment: prin + intr, principal: prin, interest: intr, balance: bal });
    }
    return { rows: rows, totalInterest: totalInt, totalPayment: P + totalInt, firstPayment: rows[0].payment };
  };

  /* ---------- 2. 예금 이자 ---------- */
  /* compound: false=단리, true=월복리. taxPct: 15.4 / 0 / 직접 */
  C.deposit = function (principal, annualRatePct, months, compound, taxPct) {
    var P = +principal, r = (+annualRatePct) / 100, n = +months, t = (+taxPct) / 100;
    if (!(P > 0) || !(n > 0) || !(r >= 0) || !(t >= 0)) return null;
    var gross = compound ? P * (Math.pow(1 + r / 12, n) - 1) : P * r * n / 12;
    var tax = Math.floor(gross * t / 10) * 10; // 원 단위 절사(10원 미만)
    return { gross: gross, tax: tax, net: gross - tax, total: P + gross - tax, principal: P };
  };

  /* ---------- 3. 적금 이자 (정액적립식, 매월 초 납입) ---------- */
  C.savings = function (monthly, annualRatePct, months, compound, taxPct) {
    var M = +monthly, r = (+annualRatePct) / 100, n = Math.round(+months), t = (+taxPct) / 100;
    if (!(M > 0) || !(n > 0) || !(r >= 0) || !(t >= 0)) return null;
    var gross = 0, k;
    if (compound) {
      for (k = 1; k <= n; k++) gross += M * (Math.pow(1 + r / 12, k) - 1);
    } else {
      gross = M * (r / 12) * n * (n + 1) / 2;
    }
    var tax = Math.floor(gross * t / 10) * 10;
    var principal = M * n;
    return { gross: gross, tax: tax, net: gross - tax, total: principal + gross - tax, principal: principal };
  };

  /* ---------- 4. 퇴직금 ---------- */
  /* start: 입사일, last: 마지막 근무일(퇴사일), wage3: 퇴직 전 3개월 임금 총액,
     bonusYear: 연간 상여금, leaveYear: 연간 연차수당 */
  C.severance = function (startStr, lastStr, wage3, bonusYear, leaveYear) {
    var s = parseDate(startStr), l = parseDate(lastStr);
    if (!s || !l || l.n < s.n) return null;
    var W = +wage3 || 0, B = +bonusYear || 0, L = +leaveYear || 0;
    if (!(W > 0)) return null;
    var retire = fromDayNumber(l.n + 1);           // 퇴직일 = 마지막 근무일 다음 날
    var from = addMonths(retire, -3);              // 산정기간 시작
    var periodDays = retire.n - from.n;            // 산정기간 총일수 (89~92일)
    var workDays = l.n - s.n + 1;                  // 재직일수
    var avgDaily = (W + B * 3 / 12 + L * 3 / 12) / periodDays;
    var pay = avgDaily * 30 * workDays / 365;
    return {
      eligible: workDays >= 365,
      workDays: workDays, periodDays: periodDays,
      periodFrom: from, periodTo: l,
      avgDaily: avgDaily, severance: pay
    };
  };

  /* ---------- 5. 만 나이 ---------- */
  C.age = function (birthStr, baseStr) {
    var b = parseDate(birthStr), t = parseDate(baseStr);
    if (!b || !t || t.n < b.n) return null;
    function bdayIn(y) { // 해당 연도의 생일 (2월 29일생은 평년에 3월 1일)
      if (b.m === 2 && b.d === 29 && !isLeap(y)) return { y: y, m: 3, d: 1, n: ymd(y, 3, 1) };
      return { y: y, m: b.m, d: b.d, n: ymd(y, b.m, b.d) };
    }
    var man = t.y - b.y;
    if (t.n < bdayIn(t.y).n) man -= 1;
    var next = bdayIn(t.y);
    if (next.n <= t.n) next = bdayIn(t.y + 1);
    if (next.n === t.n) next = bdayIn(t.y + 1);
    var isBirthday = bdayIn(t.y).n === t.n && t.n !== b.n;
    return {
      man: man, yearAge: t.y - b.y, koreanAge: t.y - b.y + 1,
      daysLived: t.n - b.n + 1, nextBirthday: next, daysToNext: next.n - t.n,
      isBirthday: isBirthday
    };
  };

  /* ---------- 6. 날짜 계산 ---------- */
  C.dateDiff = function (aStr, bStr, includeStart) {
    var a = parseDate(aStr), b = parseDate(bStr);
    if (!a || !b) return null;
    var diff = b.n - a.n;
    var days = diff + (includeStart ? (diff >= 0 ? 1 : -1) : 0);
    return { days: days, weeks: Math.floor(Math.abs(diff) / 7), restDays: Math.abs(diff) % 7 };
  };
  C.dateAdd = function (aStr, nDays, includeStart) {
    var a = parseDate(aStr), n = Math.round(+nDays);
    if (!a || isNaN(n)) return null;
    var shift = includeStart ? (n > 0 ? n - 1 : n < 0 ? n + 1 : 0) : n;
    return fromDayNumber(a.n + shift);
  };

  /* ---------- 7. 글자수 ---------- */
  C.textCount = function (text) {
    var s = String(text || '');
    var chars = Array.from(s);
    var noSpace = Array.from(s.replace(/\s/g, ''));
    var utf8 = 0, kr2 = 0, i, cp;
    for (i = 0; i < chars.length; i++) {
      cp = chars[i].codePointAt(0);
      if (chars[i] === '\n') { utf8 += 1; kr2 += 2; continue; } // 줄바꿈: 일반 1, 한글 2바이트 기준(CRLF) 2
      utf8 += cp < 0x80 ? 1 : cp < 0x800 ? 2 : cp < 0x10000 ? 3 : 4;
      kr2 += cp < 0x80 ? 1 : 2;
    }
    var trimmed = s.trim();
    return {
      withSpace: chars.length,
      withoutSpace: noSpace.length,
      words: trimmed ? trimmed.split(/\s+/).length : 0,
      lines: s ? s.split(/\r\n|\r|\n/).length : 0,
      bytesUtf8: utf8,
      bytesKr: kr2
    };
  };

  /* ---------- 8. 평수 ---------- */
  C.PYEONG = 3.305785;
  C.m2ToPyeong = function (m2) { return (+m2) / C.PYEONG; };
  C.pyeongToM2 = function (p) { return (+p) * C.PYEONG; };

  /* ---------- 9. 퍼센트 ---------- */
  C.pctOf = function (a, b) { return (+a) * (+b) / 100; };              // a의 b%
  C.pctRatio = function (a, b) { return +b === 0 ? null : (+a) / (+b) * 100; }; // a는 b의 몇 %
  C.pctChange = function (a, b) { return +a === 0 ? null : ((+b) - (+a)) / Math.abs(+a) * 100; }; // a→b 증감률
  C.pctApply = function (a, p, up) { return (+a) * (1 + (up ? 1 : -1) * (+p) / 100); };

  /* ---------- 10. 부가세 ---------- */
  C.vatFromSupply = function (supply) {
    var s = Math.round(+supply), v = Math.floor(s * 0.1);
    return { supply: s, vat: v, total: s + v };
  };
  C.vatFromTotal = function (total) {
    var t = Math.round(+total), s = Math.round(t / 1.1);
    return { supply: s, vat: t - s, total: t };
  };

  /* ---------- 11. 시급 · 월급 ---------- */
  C.WEEKS_PER_MONTH = 365 / 7 / 12; // 4.345...
  C.monthlyHours = function (weeklyHours) {
    var w = +weeklyHours;
    if (!(w > 0)) return null;
    var holiday = w >= 15 ? Math.min(w, 40) / 40 * 8 : 0; // 주휴시간
    return { holiday: holiday, hours: Math.round((w + holiday) * C.WEEKS_PER_MONTH) };
  };
  C.hourlyToMonthly = function (hourly, weeklyHours) {
    var h = C.monthlyHours(weeklyHours); if (!h || !(+hourly > 0)) return null;
    var monthly = (+hourly) * h.hours;
    return { hours: h.hours, holiday: h.holiday, monthly: monthly, yearly: monthly * 12,
      weeklyHolidayPay: (+hourly) * h.holiday };
  };
  C.monthlyToHourly = function (monthly, weeklyHours) {
    var h = C.monthlyHours(weeklyHours); if (!h || !(+monthly > 0)) return null;
    return { hours: h.hours, holiday: h.holiday, hourly: (+monthly) / h.hours };
  };

  /* ---------- 숫자 표시 ---------- */
  C.won = function (v) {
    if (v === null || v === undefined || isNaN(v)) return '-';
    return Math.round(v).toLocaleString('ko-KR') + '원';
  };
  C.num = function (v, digits) {
    if (v === null || v === undefined || isNaN(v)) return '-';
    return (+v).toLocaleString('ko-KR', { maximumFractionDigits: digits === undefined ? 2 : digits });
  };
  /* 금액을 한글 단위로 (예: 1억 2,345만 원) */
  C.korMoney = function (v) {
    v = Math.round(+v);
    if (!v) return '0원';
    var neg = v < 0; v = Math.abs(v);
    var jo = Math.floor(v / 1e12), eok = Math.floor(v % 1e12 / 1e8), man = Math.floor(v % 1e8 / 1e4), rest = v % 1e4;
    var out = [];
    if (jo) out.push(jo.toLocaleString('ko-KR') + '조');
    if (eok) out.push(eok.toLocaleString('ko-KR') + '억');
    if (man) out.push(man.toLocaleString('ko-KR') + '만');
    if (rest) out.push(rest.toLocaleString('ko-KR'));
    return (neg ? '-' : '') + out.join(' ') + '원';
  };

  if (typeof module !== 'undefined' && module.exports) module.exports = C;
  else root.SemCalc = C;
})(this);
