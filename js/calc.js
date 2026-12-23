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

  /* 기간 상한(개월). 아주 큰 수가 들어오면 회차 반복 계산으로 브라우저가 멈춰서 막는다 */
  C.MAX_MONTHS = 600;

  /* ---------- 1. 대출 이자 ---------- */
  /* method: 'equal'(원리금균등) | 'principal'(원금균등) | 'bullet'(만기일시) */
  C.loan = function (principal, annualRatePct, months, method) {
    var P = +principal, r = (+annualRatePct) / 100 / 12, n = Math.round(+months);
    if (!(P > 0) || !(n > 0) || !(r >= 0) || n > C.MAX_MONTHS) return null;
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
    if (!(M > 0) || !(n > 0) || !(r >= 0) || !(t >= 0) || n > C.MAX_MONTHS) return null;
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
    var r = fromDayNumber(a.n + shift);
    return r.y >= 1 && r.y <= 9999 ? r : null;   // 달력 범위를 벗어나면 계산하지 않음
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

  /* ---------- 12. 최저임금 · 주휴수당 ---------- */
  C.MIN_WAGE = { 2025: 10030, 2026: 10320, 2027: 10700 }; // 고용노동부 고시
  C.weeklyHoliday = function (hourly, weeklyHours) {
    var w = +weeklyHours, h = +hourly;
    if (!(w > 0) || !(h > 0)) return null;
    var eligible = w >= 15;
    var hh = eligible ? Math.min(w, 40) / 40 * 8 : 0;
    var weekly = h * hh;
    return { eligible: eligible, holidayHours: hh, weeklyPay: weekly,
      monthlyPay: weekly * C.WEEKS_PER_MONTH, weeklyWage: h * w,
      weeklyTotal: h * w + weekly, monthlyHours: C.monthlyHours(w).hours,
      monthlyTotal: h * C.monthlyHours(w).hours };
  };

  /* ---------- 13. 연차 (근로기준법 제60조, 입사일 기준) ---------- */
  C.leaveForYears = function (y) { return y < 1 ? 0 : Math.min(25, 15 + Math.floor((y - 1) / 2)); };
  C.annualLeave = function (hireStr, baseStr) {
    var h = parseDate(hireStr), b = parseDate(baseStr);
    if (!h || !b || b.n < h.n) return null;
    var years = 0; while (addMonths(h, 12 * (years + 1)).n <= b.n) years++;
    var months = 0; while (months < 11 && addMonths(h, months + 1).n <= b.n && addMonths(h, months + 1).n < addMonths(h, 12).n) months++;
    var r = { years: years, serviceDays: b.n - h.n + 1 };
    if (years < 1) {
      r.firstYear = true; r.current = months; r.monthlyAccrued = months;
      r.nextDate = months < 11 ? addMonths(h, months + 1) : addMonths(h, 12);
      r.nextDays = months < 11 ? 1 : 15;
    } else {
      r.firstYear = false; r.current = C.leaveForYears(years);
      r.periodFrom = addMonths(h, 12 * years); r.periodTo = fromDayNumber(addMonths(h, 12 * (years + 1)).n - 1);
      r.nextDate = addMonths(h, 12 * (years + 1)); r.nextDays = C.leaveForYears(years + 1);
    }
    r.table = [];
    for (var k = 1; k <= 21; k++) r.table.push({ year: k, date: addMonths(h, 12 * k), days: C.leaveForYears(k) });
    return r;
  };

  /* ---------- 14. 실업급여(구직급여) ---------- */
  /* cap: 1일 상한액, minWage: 그해 최저시급. 하한액 = 최저시급 × 80% × 1일 소정근로시간(최대 8) */
  C.UI_LIMITS = {
    2025: { cap: 66000, minWage: 10030, confirmed: true },
    2026: { cap: 68100, minWage: 10320, confirmed: true },
    2027: { cap: 68100, minWage: 10700, confirmed: false } // 상한액 개정 예정(고용노동부 개편안)
  };
  C.UI_DAYS = { // [1년 미만, 1~3년, 3~5년, 5~10년, 10년 이상]
    normal: [120, 150, 180, 210, 240],
    senior: [120, 180, 210, 240, 270] // 50세 이상 · 장애인
  };
  C.unemployment = function (lastStr, wage3, insuredIdx, senior, dailyHours) {
    var l = parseDate(lastStr), w = +wage3;
    if (!l || !(w > 0)) return null;
    var retire = fromDayNumber(l.n + 1), from = addMonths(retire, -3);
    var days = retire.n - from.n;
    /* 기준은 이직일(마지막 근무일)이 속하는 해. 자격상실일이 다음 해 1월 1일이어도
       12월 31일에 퇴직했으면 그해 최저임금·하한액·상한액을 쓴다. */
    var year = l.y;
    var lim = C.UI_LIMITS[year] || (year > 2027 ? C.UI_LIMITS[2027] : null);
    if (!lim) return { unsupported: true, year: year };
    var hrs = Math.min(8, Math.max(1, +dailyHours || 8));
    var base = w / days;                         // 기초일액(평균임금)
    var floor = Math.floor(lim.minWage * 0.8 * hrs);
    var daily = Math.min(Math.floor(base * 0.6), lim.cap);
    var applied = 'rate';
    if (daily === lim.cap && base * 0.6 > lim.cap) applied = 'cap';
    /* 고용보험법 제46조 제2항: 산정액이 하한액보다 적으면 하한액 지급.
       2027년은 하한액(68,480원)이 현행 상한액(68,100원)보다 높아 상한을 먼저 적용해도 하한이 이긴다. */
    if (daily < floor) { daily = floor; applied = 'floor'; }
    var idx = Math.max(0, Math.min(4, +insuredIdx || 0));
    var nDays = (senior ? C.UI_DAYS.senior : C.UI_DAYS.normal)[idx];
    return { year: year, periodFrom: from, periodTo: l, periodDays: days, baseDaily: base,
      daily: daily, floor: floor, cap: lim.cap, applied: applied, confirmed: lim.confirmed,
      floorOverCap: floor > lim.cap, future: year > 2027,
      days: nDays, total: daily * nDays, per28: daily * 28 };
  };

  /* ---------- 15. 연말정산 예상 (근로소득만 있는 경우, 2026년 귀속) ---------- */
  C.earnedDeduction = function (s) {
    var d;
    if (s <= 5e6) d = s * 0.7;
    else if (s <= 15e6) d = 3.5e6 + (s - 5e6) * 0.4;
    else if (s <= 45e6) d = 7.5e6 + (s - 15e6) * 0.15;
    else if (s <= 1e8) d = 12e6 + (s - 45e6) * 0.05;
    else d = 14.75e6 + (s - 1e8) * 0.02;
    return Math.floor(Math.min(d, 2e7));
  };
  C.TAX_BRACKETS = [ // [상한, 세율, 누진공제]
    [14e6, 0.06, 0], [5e7, 0.15, 1.26e6], [8.8e7, 0.24, 5.76e6], [1.5e8, 0.35, 15.44e6],
    [3e8, 0.38, 19.94e6], [5e8, 0.40, 25.94e6], [1e9, 0.42, 35.94e6], [Infinity, 0.45, 65.94e6]];
  C.incomeTax = function (base) {
    if (!(base > 0)) return 0;
    for (var i = 0; i < C.TAX_BRACKETS.length; i++) {
      var b = C.TAX_BRACKETS[i];
      if (base <= b[0]) return Math.floor(base * b[1] - b[2]);
    }
    return 0;
  };
  C.earnedTaxCredit = function (calcTax, s) {
    var c = calcTax <= 1.3e6 ? calcTax * 0.55 : 715000 + (calcTax - 1.3e6) * 0.3;
    var lim;
    if (s <= 33e6) lim = 740000;
    else if (s <= 7e7) lim = Math.max(660000, 740000 - (s - 33e6) * 0.008);
    else if (s <= 1.2e8) lim = Math.max(500000, 660000 - (s - 7e7) / 2);
    else lim = Math.max(200000, 500000 - (s - 1.2e8) / 2);
    return Math.floor(Math.min(c, lim));
  };
  C.childTaxCredit = function (n) {
    n = Math.max(0, Math.floor(+n || 0));
    if (n === 0) return 0; if (n === 1) return 250000;
    return 550000 + (n - 2) * 400000;
  };
  C.cardDeduction = function (s, credit, debit, kids) {
    credit = +credit || 0; debit = +debit || 0;
    var thr = s * 0.25;
    var cEx = Math.max(0, credit - thr);
    var dEx = Math.max(0, debit - Math.max(0, thr - credit));
    var raw = cEx * 0.15 + dEx * 0.3;
    var k = Math.max(0, Math.floor(+kids || 0));
    var lim = s <= 7e7 ? 3e6 + Math.min(k, 2) * 5e5 : 2.5e6 + Math.min(k, 2) * 2.5e5;
    return { raw: Math.floor(raw), limit: lim, value: Math.floor(Math.min(raw, lim)), threshold: thr };
  };
  /* o: salary, paid, people, kids, childCredit, pension, health, credit, debit,
        pensionSave, rent, insurance, medical, edu, donation */
  C.yearEndTax = function (o) {
    var s = +o.salary; if (!(s > 0)) return null;
    var f = function (k) { var v = +o[k]; return v > 0 ? v : 0; };
    var earned = s - C.earnedDeduction(s);
    var people = Math.max(1, Math.floor(+o.people || 1));
    var personal = people * 1.5e6;
    var card = C.cardDeduction(s, f('credit'), f('debit'), f('kids'));
    var common = personal + f('pension') + card.value;
    var eCredit, child = C.childTaxCredit(f('childCredit'));
    var pRate = s <= 5.5e7 ? 0.15 : 0.12;
    var pensionCr = Math.floor(Math.min(f('pensionSave'), 9e6) * pRate);
    var rentCr = s <= 8e7 ? Math.floor(Math.min(f('rent'), 1e7) * (s <= 5.5e7 ? 0.17 : 0.15)) : 0;
    var insCr = Math.floor(Math.min(f('insurance'), 1e6) * 0.12);
    var medCr = Math.floor(Math.max(0, f('medical') - s * 0.03) * 0.15);
    var eduCr = Math.floor(f('edu') * 0.15);
    var don = f('donation');
    var donCr = Math.floor(Math.min(don, 1e7) * 0.15 + Math.max(0, don - 1e7) * 0.3);
    var special = insCr + medCr + eduCr + donCr;
    function path(useSpecial) {
      var base = Math.max(0, earned - common - (useSpecial ? f('health') : 0));
      base = Math.floor(base);
      var tax = C.incomeTax(base);
      var ec = C.earnedTaxCredit(tax, s);
      var credits = ec + child + pensionCr + (useSpecial ? special + rentCr : 130000);
      var det = Math.max(0, tax - credits);
      return { base: base, calcTax: tax, earnedCredit: ec, credits: credits, determined: det,
        special: useSpecial };
    }
    var A = path(true), B = path(false);
    var best = B.determined < A.determined ? B : A;
    var paid = f('paid');
    var det = best.determined, local = Math.floor(det * 0.1);
    return { salary: s, earnedIncome: earned, personal: personal, card: card,
      childCredit: child, pensionCredit: pensionCr, rentCredit: rentCr, specialCredit: special,
      result: best, other: best === A ? B : A, determined: det, localTax: local,
      paid: paid, refund: paid - det, refundLocal: Math.floor(paid * 0.1) - local,
      refundTotal: (paid - det) + (Math.floor(paid * 0.1) - local),
      effectiveRate: det / s * 100 };
  };
  /* 4대보험 근로자 부담분 대략 추정(2026년 요율, 상한 미반영) */
  C.insuranceEstimate = function (s) {
    s = +s || 0;
    return { pension: Math.round(s * 0.0475), health: Math.round(s * (0.03595 + 0.004724 + 0.009)) };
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
