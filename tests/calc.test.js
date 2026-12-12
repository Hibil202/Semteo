const C = require('../src/js/calc.js');
const assert = require('assert');
let n = 0; const ok = (c, m) => { assert(c, m); n++; };
const near = (a, b, tol=1) => Math.abs(a-b) <= tol;
// 대출: 1억, 연 5%, 360개월 원리금균등 → 월 536,822원 (일반 공식값)
let L = C.loan(100000000, 5, 360, 'equal');
ok(near(L.firstPayment, 536822, 1), 'loan equal ' + L.firstPayment);
ok(near(L.rows[359].balance, 0, 0.01), 'loan end balance');
ok(near(L.totalPayment, L.firstPayment*360, 1), 'loan total '+L.totalPayment);
// 원금균등: 1200만 12개월 연 12% → 첫달 원금 100만 + 이자 12만
L = C.loan(12000000, 12, 12, 'principal');
ok(near(L.rows[0].payment, 1120000, 0.01) && near(L.rows[11].payment, 1010000, 0.01), 'loan principal');
ok(near(L.totalInterest, 780000, 0.01), 'principal total int');
L = C.loan(12000000, 12, 12, 'bullet');
ok(near(L.rows[0].payment, 120000) && near(L.rows[11].payment, 12120000), 'bullet');
L = C.loan(1200000, 0, 12, 'equal'); ok(near(L.firstPayment, 100000), 'zero rate');
// 예금: 1000만 연 3% 12개월 단리 → 30만, 세금 46,200, 실수령 253,800
let D = C.deposit(10000000, 3, 12, false, 15.4);
ok(near(D.gross, 300000, 0.01) && D.tax === 46200 && near(D.net, 253800, 0.01), 'deposit simple');
D = C.deposit(10000000, 3, 12, true, 0);
ok(near(D.gross, 304159.569, 0.01), 'deposit compound '+D.gross);
// 적금: 월 10만 12개월 연 5% 단리 → 100000*0.05/12*78 = 32,500
let S = C.savings(100000, 5, 12, false, 15.4);
ok(near(S.gross, 32500, 0.01) && S.tax === 5000 && S.principal === 1200000, 'savings simple '+S.tax);
S = C.savings(100000, 5, 12, true, 0); ok(S.gross > 32500 && S.gross < 33500, 'savings compound '+S.gross);
// 퇴직금: 2023-01-01 ~ 2025-12-31(3년=1096일), 3개월 임금 900만 → 평균임금 900만/92일
let R = C.severance('2023-01-01', '2025-12-31', 9000000, 0, 0);
ok(R.workDays === 1096 && R.periodDays === 92, 'sev days '+R.workDays+' '+R.periodDays);
ok(near(R.severance, 9000000/92*30*1096/365, 0.01) && R.eligible, 'sev pay');
ok(R.periodFrom.m === 10 && R.periodFrom.d === 1, 'sev from');
R = C.severance('2025-03-01', '2025-12-31', 6000000, 0, 0); ok(!R.eligible, 'under 1y');
// 만나이
let A = C.age('2000-06-15', '2026-06-14'); ok(A.man === 25 && A.yearAge === 26 && A.koreanAge === 27, 'age before');
A = C.age('2000-06-15', '2026-06-15'); ok(A.man === 26 && A.isBirthday && A.daysToNext === 365, 'age on bday '+A.daysToNext);
A = C.age('2004-02-29', '2025-02-28'); ok(A.man === 20, 'leap before');
A = C.age('2004-02-29', '2025-03-01'); ok(A.man === 21, 'leap after');
A = C.age('2004-02-29', '2028-02-29'); ok(A.man === 24, 'leap on');
// 날짜
ok(C.dateDiff('2026-01-01', '2026-12-31', false).days === 364, 'diff');
ok(C.dateDiff('2026-01-01', '2026-12-31', true).days === 365, 'diff incl');
let d = C.dateAdd('2026-01-01', 100, true); ok(d.m === 4 && d.d === 10, '100일 incl '+C.fmtDate(d));
d = C.dateAdd('2026-01-31', 1, false); ok(d.m === 2 && d.d === 1, 'add1');
ok(C.addMonths(C.parseDate('2026-03-31'), -1).d === 28, 'addMonths clamp');
ok(C.parseDate('2026-02-30') === null, 'bad date');
// 글자수
let T = C.textCount('안녕 hi\n반가워');
ok(T.withSpace === 9 && T.withoutSpace === 7 && T.words === 3 && T.lines === 2, 'text '+JSON.stringify(T));
ok(T.bytesUtf8 === 3*5+2+1+1 && T.bytesKr === 2*5+2+1+2, 'bytes '+T.bytesUtf8+' '+T.bytesKr);
ok(C.textCount('').lines === 0, 'empty');
// 평수
ok(near(C.m2ToPyeong(84), 25.41, 0.01), 'pyeong'); ok(near(C.pyeongToM2(32), 105.785, 0.001), 'm2');
// 퍼센트
ok(C.pctOf(200, 15) === 30 && C.pctRatio(30, 200) === 15 && C.pctChange(100, 120) === 20 && near(C.pctApply(100, 10, false), 90, 1e-9), 'pct');
// 부가세
let V = C.vatFromSupply(100000); ok(V.vat === 10000 && V.total === 110000, 'vat1');
V = C.vatFromTotal(110000); ok(V.supply === 100000 && V.vat === 10000, 'vat2');
V = C.vatFromTotal(15000); ok(V.supply === 13636 && V.vat === 1364, 'vat3 '+V.supply);
// 시급
let H = C.hourlyToMonthly(10000, 40); ok(H.hours === 209 && H.monthly === 2090000 && H.holiday === 8, 'hourly 40');
H = C.hourlyToMonthly(10000, 20); ok(H.hours === 104 && H.holiday === 4, 'hourly 20 '+H.hours);
H = C.hourlyToMonthly(10000, 14); ok(H.holiday === 0 && H.hours === 61, 'hourly 14 '+H.hours);
ok(near(C.monthlyToHourly(2090000, 40).hourly, 10000, 1e-9), 'to hourly');
ok(C.korMoney(123456789) === '1억 2,345만 6,789원', 'kor '+C.korMoney(123456789));
console.log('모든 테스트 통과:', n, '개');
