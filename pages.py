# -*- coding: utf-8 -*-
"""셈터 페이지 내용. 계산기 하나 = TOOLS 항목 하나."""

MONEY_TAX = """<fieldset><legend>이자 과세</legend><div class="opts">
<label><input type="radio" name="tax" value="15.4" checked> 일반과세 15.4%</label>
<label><input type="radio" name="tax" value="0"> 비과세</label>
<label><input type="radio" name="tax" value="custom"> 직접 입력</label>
</div></fieldset>
<label class="f"><span class="t">세율 직접 입력 (%)</span><input id="taxcustom" type="text" inputmode="decimal" value="1.4" disabled></label>"""

COMPOUND = """<fieldset><legend>이자 방식</legend><div class="opts">
<label><input type="radio" name="ctype" value="simple" checked> 단리</label>
<label><input type="radio" name="ctype" value="compound"> 월복리</label>
</div></fieldset>"""

TOOLS = [
# ---------------------------------------------------------------- 대출
{
"slug": "loan-interest", "tool": "loan", "group": "돈 · 금융",
"name": "대출 이자 계산기", "short": "원리금균등·원금균등·만기일시 월 상환액",
"title": "대출 이자 계산기 - 원리금균등·원금균등·만기일시 상환 비교",
"h1": "대출 이자 계산기",
"desc": "대출 금액, 금리, 기간만 넣으면 원리금균등·원금균등·만기일시 상환 방식별 월 상환액, 총 이자, 회차별 상환 스케줄을 바로 계산합니다.",
"lead": "금액·금리·기간을 넣으면 매달 갚을 돈과 총 이자가 바로 나와요. 상환 방식을 바꿔 가며 비교해 보세요.",
"form": """<label class="f"><span class="t">대출 금액 (원)</span><input id="amount" class="money" type="text" inputmode="numeric" value="100000000"></label>
<div class="row"><label class="f"><span class="t">연 금리 (%)</span><input id="rate" type="text" inputmode="decimal" value="4.5"></label>
<label class="f"><span class="t">대출 기간 (개월)</span><input id="months" type="text" inputmode="numeric" value="360"></label></div>
<fieldset><legend>상환 방식</legend><div class="opts">
<label><input type="radio" name="method" value="equal" checked> 원리금균등</label>
<label><input type="radio" name="method" value="principal"> 원금균등</label>
<label><input type="radio" name="method" value="bullet"> 만기일시</label></div></fieldset>""",
"content": """<h2>상환 방식 3가지, 무엇이 다를까</h2>
<p><b>원리금균등상환</b>은 원금과 이자를 합친 금액을 매달 똑같이 갚는 방식이에요. 처음에는 이자 비중이 크고, 갈수록 원금 비중이 커집니다. 매달 나가는 돈이 일정해서 생활비 계획을 세우기 쉬워 주택담보대출에서 가장 많이 씁니다.</p>
<p><b>원금균등상환</b>은 원금을 기간으로 똑같이 나눠 갚고, 이자는 남은 원금에만 붙는 방식이에요. 첫 달 부담이 가장 크지만 매달 줄어들고, 총 이자는 원리금균등보다 적습니다.</p>
<p><b>만기일시상환</b>은 기간 동안 이자만 내다가 만기에 원금을 한 번에 갚는 방식이에요. 매달 부담은 가장 작지만 원금이 줄지 않아 총 이자는 가장 큽니다. 신용대출·전세자금대출에서 흔합니다.</p>
<h2>계산 공식</h2>
<div class="formula">월 금리 r = 연 금리 ÷ 12, 기간 n개월<br>
원리금균등 월 상환액 = 원금 × r × (1+r)<sup>n</sup> ÷ ((1+r)<sup>n</sup> − 1)<br>
원금균등 k회차 상환액 = 원금 ÷ n + 남은 원금 × r<br>
만기일시 월 이자 = 원금 × r</div>
<h2>예시: 1억 원, 연 5%, 30년(360개월)</h2>
<table><thead><tr><th>방식</th><th>첫 달 상환액</th><th>총 이자</th></tr></thead><tbody>
<tr><td>원리금균등</td><td>536,822원</td><td>약 9,326만 원</td></tr>
<tr><td>원금균등</td><td>694,444원</td><td>약 7,521만 원</td></tr>
<tr><td>만기일시</td><td>416,667원</td><td>1억 5,000만 원</td></tr></tbody></table>
<p>같은 금리라도 갚는 방식에 따라 총 이자가 수천만 원 차이 날 수 있어요. 월 부담을 감당할 수 있다면 원금균등이 이자를 가장 아끼는 방법입니다.</p>
<h2>계산 결과와 실제 금액이 다를 수 있는 이유</h2>
<p>은행은 실제 날짜(일수) 기준으로 이자를 계산하고, 변동금리는 기간 중 금리가 바뀝니다. 거치기간, 중도상환수수료, 원 단위 절사 방식에 따라서도 차이가 생기니, 계약 전에는 꼭 금융사가 주는 상환 스케줄을 확인하세요.</p>""",
"faq": [
("원리금균등과 원금균등 중 무엇이 유리한가요?", "총 이자만 보면 원금균등이 적어요. 다만 초기 상환액이 커서 매달 현금 흐름이 빠듯하다면 원리금균등이 더 안정적입니다."),
("중간에 일부를 갚으면 이자가 얼마나 줄어드나요?", "남은 원금이 줄어든 만큼 이후 이자가 줄어요. 갚은 뒤 남은 원금과 남은 기간을 다시 넣어 계산하면 대략 알 수 있습니다. 중도상환수수료는 따로 확인하세요."),
("금리를 0.1%p만 낮춰도 차이가 큰가요?", "1억 원, 30년 원리금균등 기준으로 금리가 5%에서 4.9%로 내려가면 월 상환액이 약 6천 원, 총 이자는 약 219만 원 줄어요. 기간이 길수록 차이가 커집니다."),
("거치기간이 있는 대출은 어떻게 계산하나요?", "거치기간에는 이자만 내므로 그 기간은 만기일시 방식으로, 이후 기간은 선택한 상환 방식으로 나눠 계산하면 됩니다."),
],
"related": ["deposit-interest", "savings-interest", "percent"],
},
# ---------------------------------------------------------------- 예금
{
"slug": "deposit-interest", "tool": "deposit", "group": "돈 · 금융",
"name": "예금 이자 계산기", "short": "정기예금 세후 만기 수령액",
"title": "예금 이자 계산기 - 정기예금 세후 이자·만기 수령액 (단리·월복리)",
"h1": "예금 이자 계산기",
"desc": "정기예금 금액, 금리, 기간을 넣으면 이자소득세 15.4%를 뺀 세후 이자와 만기 수령액을 단리·월복리로 계산합니다.",
"lead": "목돈을 맡기면 만기에 실제로 얼마를 받는지, 세금까지 빼서 보여 드려요.",
"form": """<label class="f"><span class="t">예치 금액 (원)</span><input id="amount" class="money" type="text" inputmode="numeric" value="10000000"></label>
<div class="row"><label class="f"><span class="t">연 금리 (%)</span><input id="rate" type="text" inputmode="decimal" value="3.0"></label>
<label class="f"><span class="t">기간 (개월)</span><input id="months" type="text" inputmode="numeric" value="12"></label></div>
""" + COMPOUND + MONEY_TAX,
"content": """<h2>예금 이자는 이렇게 계산돼요</h2>
<div class="formula">단리 이자 = 원금 × 연 금리 × 개월 수 ÷ 12<br>
월복리 이자 = 원금 × (1 + 연 금리 ÷ 12)<sup>개월 수</sup> − 원금<br>
세후 이자 = 세전 이자 − 이자소득세(15.4%)</div>
<p>은행 정기예금은 대부분 <b>단리</b>예요. 일부 저축은행·상호금융 상품이 월복리를 제공하는데, 같은 금리라면 복리가 조금 더 많습니다.</p>
<h2>15.4%는 어디서 나오나요?</h2>
<p>예금 이자는 이자소득이라 소득세 14%와 지방소득세 1.4%(소득세의 10%)를 합쳐 15.4%를 원천징수해요. 은행이 이자를 줄 때 미리 떼고 지급합니다. 비과세·세금우대 상품은 세율이 다르니 가입한 상품 안내를 확인하고 ‘직접 입력’에 넣어 계산하세요.</p>
<h2>예시: 1,000만 원, 연 3.5%, 12개월</h2>
<table><thead><tr><th>구분</th><th>단리</th><th>월복리</th></tr></thead><tbody>
<tr><td>세전 이자</td><td>350,000원</td><td>약 355,670원</td></tr>
<tr><td>세금(15.4%)</td><td>53,900원</td><td>약 54,770원</td></tr>
<tr><td>만기 수령액</td><td>10,296,100원</td><td>약 10,300,900원</td></tr></tbody></table>
<p>금리 3.5%라고 해도 세금을 떼면 실제로 손에 쥐는 이자는 약 2.96% 수준이에요. 상품을 비교할 때는 세후 금액으로 보는 게 정확합니다.</p>""",
"faq": [
("예금과 적금 중 이자를 더 많이 받는 건?", "같은 금리, 같은 총액이라면 예금이 더 많아요. 적금은 매달 넣는 돈이 넣은 시점부터만 이자를 받기 때문입니다. 적금 이자는 적금 이자 계산기에서 확인하세요."),
("중도해지하면 이자는 어떻게 되나요?", "약정 금리가 아니라 훨씬 낮은 중도해지 금리가 적용돼요. 금리는 상품마다 다르니 상품설명서를 확인하세요."),
("이자소득이 많으면 세금이 더 나오나요?", "이자·배당소득이 1년에 2,000만 원을 넘으면 금융소득 종합과세 대상이 되어 다른 소득과 합산해 세금을 다시 계산합니다."),
("월복리와 연복리는 뭐가 다른가요?", "이자를 원금에 붙이는 주기 차이예요. 월복리는 매달, 연복리는 1년마다 붙여서 같은 금리라면 월복리가 조금 더 많습니다."),
],
"related": ["savings-interest", "loan-interest", "percent"],
},
# ---------------------------------------------------------------- 적금
{
"slug": "savings-interest", "tool": "savings", "group": "돈 · 금융",
"name": "적금 이자 계산기", "short": "매달 넣는 적금의 세후 만기액",
"title": "적금 이자 계산기 - 월 납입 적금 세후 이자·만기 수령액",
"h1": "적금 이자 계산기",
"desc": "월 납입액, 금리, 기간을 넣으면 정액적립식 적금의 세전·세후 이자와 만기 수령액을 단리·월복리로 계산합니다.",
"lead": "매달 넣는 적금이 만기에 얼마가 되는지 세금까지 계산해 드려요.",
"form": """<label class="f"><span class="t">월 납입액 (원)</span><input id="amount" class="money" type="text" inputmode="numeric" value="500000"></label>
<div class="row"><label class="f"><span class="t">연 금리 (%)</span><input id="rate" type="text" inputmode="decimal" value="4.0"></label>
<label class="f"><span class="t">기간 (개월)</span><input id="months" type="text" inputmode="numeric" value="12"></label></div>
""" + COMPOUND + MONEY_TAX,
"content": """<h2>적금 이자가 생각보다 적은 이유</h2>
<p>연 4% 적금에 1년 동안 매달 50만 원, 총 600만 원을 넣으면 이자가 24만 원일 것 같지만 실제로는 약 13만 원이에요. 첫 달에 넣은 돈은 12개월 이자를 받지만, 마지막 달에 넣은 돈은 1개월 이자만 받기 때문입니다. 평균하면 원금 전체가 약 6.5개월만 이자를 받는 셈이에요.</p>
<h2>계산 공식 (매달 초 납입 기준)</h2>
<div class="formula">단리 이자 = 월 납입액 × (연 금리 ÷ 12) × n × (n + 1) ÷ 2<br>
월복리 이자 = Σ 월 납입액 × ((1 + 연 금리 ÷ 12)<sup>k</sup> − 1), k = 1 ~ n<br>
세후 이자 = 세전 이자 − 15.4%</div>
<h2>예시: 월 50만 원, 연 4%, 12개월 (단리)</h2>
<table><tbody>
<tr><td>원금 합계</td><td>6,000,000원</td></tr>
<tr><td>세전 이자</td><td>130,000원</td></tr>
<tr><td>세금(15.4%)</td><td>20,020원</td></tr>
<tr><td>만기 수령액</td><td>6,109,980원</td></tr></tbody></table>
<h2>더 받는 방법</h2>
<p>적금 금리가 예금보다 높아 보여도 실제 이자는 비슷하거나 적을 수 있어요. 이미 목돈이 있다면 예금이, 매달 모으는 습관이 필요하다면 적금이 맞습니다. 자유적립식 적금은 넣은 날짜마다 이자가 달라 이 계산과 차이가 날 수 있어요.</p>""",
"faq": [
("적금 금리 5%면 1년에 5% 받는 거 아닌가요?", "아니에요. 금리는 연 기준이고, 매달 넣는 돈마다 기간이 달라 실제 이자는 총 납입액의 약 2.7% 수준(12개월 기준)이에요."),
("자유적립식도 계산할 수 있나요?", "매달 같은 금액을 같은 날 넣는다고 가정하면 비슷하게 맞아요. 불규칙하게 넣으면 은행 계산과 차이가 날 수 있습니다."),
("만기 후 그냥 두면 이자가 붙나요?", "만기 후에는 대부분 아주 낮은 만기 후 금리가 적용돼요. 만기가 되면 찾아서 새 상품에 넣는 게 좋습니다."),
],
"related": ["deposit-interest", "loan-interest", "percent"],
},
# ---------------------------------------------------------------- 퇴직금
{
"slug": "severance-pay", "tool": "severance", "group": "일 · 급여",
"name": "퇴직금 계산기", "short": "평균임금으로 예상 퇴직금 계산",
"title": "퇴직금 계산기 - 입사일·퇴사일로 예상 퇴직금 계산 (평균임금 기준)",
"h1": "퇴직금 계산기",
"desc": "입사일, 마지막 근무일, 퇴직 전 3개월 임금을 넣으면 근로자퇴직급여 보장법 기준 1일 평균임금과 예상 퇴직금(세전)을 계산합니다.",
"lead": "입사일과 퇴사일, 최근 3개월 월급만 있으면 예상 퇴직금을 알 수 있어요.",
"form": """<div class="row"><label class="f"><span class="t">입사일</span><input id="start" type="date" value="2022-03-02"></label>
<label class="f"><span class="t">마지막 근무일</span><input id="last" type="date" value="2025-12-31"></label></div>
<label class="f"><span class="t">퇴직 전 3개월 임금 총액 (원, 세전)</span><input id="wage3" class="money" type="text" inputmode="numeric" value="9000000"></label>
<div class="row"><label class="f"><span class="t">연간 상여금 (원, 없으면 0)</span><input id="bonus" class="money" type="text" inputmode="numeric" value="0"></label>
<label class="f"><span class="t">연간 연차수당 (원, 없으면 0)</span><input id="leave" class="money" type="text" inputmode="numeric" value="0"></label></div>""",
"content": """<h2>퇴직금 받을 수 있는 조건</h2>
<p>근로자퇴직급여 보장법에 따라 <b>같은 회사에서 1년 이상</b> 일했고, <b>4주 평균 1주 소정근로시간이 15시간 이상</b>이면 정규직·계약직·아르바이트 구분 없이 퇴직금을 받을 수 있어요. 회사는 퇴직일로부터 14일 안에 지급해야 하며, 당사자가 합의하면 기일을 연장할 수 있습니다.</p>
<h2>계산 공식</h2>
<div class="formula">1일 평균임금 = (퇴직 전 3개월 임금 총액 + 연간 상여금 × 3/12 + 연간 연차수당 × 3/12) ÷ 퇴직 전 3개월 총일수<br>
퇴직금 = 1일 평균임금 × 30 × (재직일수 ÷ 365)</div>
<p>‘퇴직 전 3개월’은 마지막 근무일 다음 날(퇴직일) 전날까지의 3개월이라 89~92일이 됩니다. 기본급뿐 아니라 매달 정기적으로 받는 수당(식대·직책수당 등)도 임금에 들어가요. 계산한 평균임금이 통상임금보다 적으면 통상임금으로 계산합니다.</p>
<h2>예시</h2>
<p>2022년 3월 2일 입사, 2025년 12월 31일까지 근무, 월급 300만 원(3개월 900만 원), 연 상여금 300만 원이라면 재직일수 1,401일, 1일 평균임금 약 105,978원으로 <b>예상 퇴직금은 약 1,220만 원</b>이에요.</p>
<h2>참고하세요</h2>
<p>계산 결과는 세금(퇴직소득세)을 떼기 전 금액이에요. 퇴직연금(DB·DC형)에 가입된 회사는 운용 방식에 따라 실제 금액이 다를 수 있으니, 정확한 금액은 회사 인사팀이나 고용노동부 안내를 확인하세요.</p>""",
"faq": [
("1년에서 하루라도 모자라면 못 받나요?", "법정 퇴직금은 계속근로기간 1년 이상이 조건이라 1년 미만이면 받을 수 없어요. 회사 규정이 더 유리하면 그 규정을 따릅니다."),
("아르바이트도 퇴직금을 받나요?", "네. 1년 이상, 4주 평균 주 15시간 이상 일했다면 아르바이트도 받을 수 있어요."),
("퇴사 전 마지막 3개월 월급이 줄었으면 손해인가요?", "육아휴직·병가 등 법에서 정한 기간은 평균임금 계산에서 빼고 계산하도록 되어 있어요. 일반적인 감봉은 그대로 반영됩니다."),
("퇴직금에도 세금이 붙나요?", "네, 퇴직소득세가 붙어요. 근속연수가 길수록 공제가 커서 일반 소득보다는 세 부담이 낮은 편입니다."),
],
"related": ["unemployment-benefit", "annual-leave", "hourly-wage"],
},
# ---------------------------------------------------------------- 시급 월급
{
"slug": "hourly-wage", "tool": "wage", "group": "일 · 급여",
"name": "시급 월급 계산기", "short": "주휴수당 포함 시급↔월급 변환",
"title": "시급 월급 계산기 - 주휴수당 포함 시급↔월급·연봉 변환",
"h1": "시급 월급 계산기 (주휴수당 포함)",
"desc": "시급과 주 근로시간을 넣으면 주휴수당을 포함한 월급과 연봉을, 월급을 넣으면 환산 시급을 계산합니다. 주 40시간 기준 월 209시간.",
"lead": "알바 시급으로 한 달에 얼마 받는지, 월급이 시급으로 얼마인지 주휴수당까지 계산해요.",
"form": """<fieldset><legend>무엇을 계산할까요?</legend><div class="opts">
<label><input type="radio" name="wmode" value="hourly" checked> 시급 → 월급</label>
<label><input type="radio" name="wmode" value="monthly"> 월급 → 시급</label></div></fieldset>
<label class="f"><span class="t">금액 (원)</span><input id="amount" class="money" type="text" inputmode="numeric" value="10320"></label>
<label class="f"><span class="t">1주 근로시간 (시간)</span><input id="weekly" type="text" inputmode="decimal" value="40"></label>""",
"content": """<h2>주휴수당이란?</h2>
<p>1주 소정근로시간이 15시간 이상이고 그 주에 정해진 날을 모두 일했다면, 일하지 않은 하루치 임금을 더 받는데 이것이 주휴수당이에요(근로기준법 제55조). 주 40시간이면 8시간분, 주 20시간이면 4시간분이 붙습니다.</p>
<h2>계산 공식</h2>
<div class="formula">주휴시간 = 1주 근로시간 ÷ 40 × 8 (최대 8시간, 15시간 미만이면 0)<br>
월 환산시간 = (1주 근로시간 + 주휴시간) × (365 ÷ 7 ÷ 12)<br>
월급 = 시급 × 월 환산시간</div>
<p>주 40시간이면 (40 + 8) × 4.345 ≈ <b>209시간</b>이에요. 월급제 직장인의 최저임금 월급을 계산할 때 쓰는 그 209시간입니다.</p>
<h2>예시</h2>
<table><thead><tr><th>시급 · 주 근로시간</th><th>월 환산시간</th><th>월급(세전)</th></tr></thead><tbody>
<tr><td>10,320원 · 40시간</td><td>209시간</td><td>2,156,880원</td></tr>
<tr><td>12,000원 · 25시간</td><td>130시간</td><td>1,560,000원</td></tr></tbody></table>
<p>최저임금은 해마다 바뀌어요. 계산 전에 최저임금위원회나 고용노동부에서 올해 최저시급을 확인하고 넣으세요. 위 예시의 10,320원은 2026년 최저시급입니다.</p>""",
"faq": [
("주 15시간 미만이면 주휴수당이 없나요?", "네. 4주 평균 1주 소정근로시간이 15시간 미만이면 주휴수당과 퇴직금 대상이 아니에요."),
("세후 실수령액도 나오나요?", "이 계산기는 세전 금액이에요. 4대보험과 소득세는 고용 형태·부양가족에 따라 달라집니다."),
("하루라도 결근하면 주휴수당이 없나요?", "그 주에 정해진 근무일을 모두 나와야 그 주의 주휴수당이 생겨요. 지각·조퇴는 결근이 아니라서 주휴수당에 영향이 없습니다."),
],
"related": ["weekly-holiday-pay", "severance-pay", "year-end-tax"],
},
# ---------------------------------------------------------------- 부가세
{
"slug": "vat", "tool": "vat", "group": "돈 · 금융",
"name": "부가세 계산기", "short": "공급가액·부가세·합계 금액",
"title": "부가세 계산기 - 공급가액·부가세 10%·합계 금액 계산",
"h1": "부가세 계산기",
"desc": "공급가액을 넣으면 부가세 10%와 합계를, 합계 금액을 넣으면 공급가액과 부가세를 나눠 계산합니다. 세금계산서·견적서 작성에 바로 쓰세요.",
"lead": "견적서·세금계산서 쓸 때 공급가액과 부가세를 1초 만에 나눠 드려요.",
"form": """<fieldset><legend>입력한 금액은</legend><div class="opts">
<label><input type="radio" name="vmode" value="supply" checked> 공급가액 (부가세 별도)</label>
<label><input type="radio" name="vmode" value="total"> 합계 (부가세 포함)</label></div></fieldset>
<label class="f"><span class="t">금액 (원)</span><input id="amount" class="money" type="text" inputmode="numeric" value="1100000"></label>""",
"content": """<h2>계산 공식</h2>
<div class="formula">부가세 별도 금액(공급가액)에서: 부가세 = 공급가액 × 10%, 합계 = 공급가액 × 1.1<br>
부가세 포함 금액(합계)에서: 공급가액 = 합계 ÷ 1.1, 부가세 = 합계 − 공급가액</div>
<p>합계 금액을 1.1로 나누면 원 단위 소수점이 생기는 경우가 많아요. 이 계산기는 공급가액을 반올림하고 나머지를 부가세로 잡아, 공급가액 + 부가세 = 합계가 정확히 맞도록 계산합니다.</p>
<h2>예시</h2>
<table><thead><tr><th>입력</th><th>공급가액</th><th>부가세</th><th>합계</th></tr></thead><tbody>
<tr><td>공급가액 1,000,000원</td><td>1,000,000원</td><td>100,000원</td><td>1,100,000원</td></tr>
<tr><td>합계 15,000원</td><td>13,636원</td><td>1,364원</td><td>15,000원</td></tr></tbody></table>
<h2>‘VAT 별도’와 ‘VAT 포함’</h2>
<p>견적서에 ‘VAT 별도’라고 적혀 있으면 적힌 금액에 10%를 더 내야 하고, ‘VAT 포함’이면 적힌 금액이 최종 금액이에요. 간이과세자는 업종별 부가가치율을 곱해 납부세액을 계산하므로 실제 납부할 세금은 이 계산과 다를 수 있습니다.</p>""",
"faq": [
("부가세는 누가 내나요?", "최종 소비자가 물건값에 포함해 내고, 사업자가 그 돈을 모아 신고·납부해요."),
("면세 품목도 있나요?", "쌀·채소 같은 가공되지 않은 식료품, 의료, 교육 서비스 등은 부가세가 면제돼요."),
("부가세 신고는 언제 하나요?", "일반과세 개인사업자는 1월과 7월에 반기별로, 간이과세자는 1년에 한 번 1월에 신고해요. 법인은 분기마다 신고합니다."),
],
"related": ["percent", "hourly-wage", "loan-interest"],
},
# ---------------------------------------------------------------- 퍼센트
{
"slug": "percent", "tool": "percent", "group": "생활 · 단위",
"name": "퍼센트 계산기", "short": "% 값, 비율, 증감률, 할인가",
"title": "퍼센트 계산기 - 몇 퍼센트, 비율, 증감률, 할인 가격 계산",
"h1": "퍼센트 계산기",
"desc": "A의 B%는 얼마인지, A가 B의 몇 %인지, A에서 B로 몇 % 올랐는지, 할인가와 인상가를 한 화면에서 계산합니다.",
"lead": "필요한 칸에만 숫자를 넣으면 바로 계산돼요.",
"form": """<p class="small">① A의 B%는?</p><div class="row"><label class="f"><span class="t">A</span><input id="p1a" type="text" inputmode="decimal" value="50000"></label><label class="f"><span class="t">B (%)</span><input id="p1b" type="text" inputmode="decimal" value="15"></label></div>
<p class="small">② A는 B의 몇 %?</p><div class="row"><label class="f"><span class="t">A</span><input id="p2a" type="text" inputmode="decimal"></label><label class="f"><span class="t">B</span><input id="p2b" type="text" inputmode="decimal"></label></div>
<p class="small">③ A에서 B로 바뀌면 몇 % 변했나?</p><div class="row"><label class="f"><span class="t">처음 값 A</span><input id="p3a" type="text" inputmode="decimal"></label><label class="f"><span class="t">나중 값 B</span><input id="p3b" type="text" inputmode="decimal"></label></div>
<p class="small">④ A를 B% 올리거나 내리면? (할인가·인상가)</p><div class="row"><label class="f"><span class="t">A</span><input id="p4a" type="text" inputmode="decimal"></label><label class="f"><span class="t">B (%)</span><input id="p4b" type="text" inputmode="decimal"></label></div>""",
"content": """<h2>상황별 공식</h2>
<div class="formula">① A의 B% = A × B ÷ 100<br>② A는 B의 몇 % = A ÷ B × 100<br>③ 증감률 = (나중 값 − 처음 값) ÷ 처음 값 × 100<br>④ B% 할인가 = A × (1 − B ÷ 100), 인상가 = A × (1 + B ÷ 100)</div>
<h2>퍼센트와 퍼센트포인트(%p)</h2>
<p>금리가 3%에서 4%로 오르면 ‘1%포인트(%p) 올랐다’고 말해요. 퍼센트로 따지면 3에서 4로 33% 오른 것입니다. 뉴스나 대출 금리를 볼 때 이 둘을 구분하면 헷갈리지 않아요.</p>
<h2>할인을 두 번 받으면?</h2>
<p>20% 할인 후 추가 10% 할인은 30% 할인이 아니라 28% 할인이에요. 10,000원 × 0.8 × 0.9 = 7,200원이 되기 때문입니다. ④번 칸으로 두 번 나눠 계산해 보세요.</p>
<h2>올랐다가 같은 비율로 내리면 원래대로?</h2>
<p>아니에요. 100이 50% 올라 150이 된 뒤 50% 내리면 75가 됩니다. 기준이 되는 값이 바뀌기 때문이에요.</p>""",
"faq": [
("할인율은 어떻게 구하나요?", "③번에 원래 가격과 할인 가격을 넣으면 감소율이 할인율이에요. 예를 들어 50,000원 → 40,000원은 20% 할인입니다."),
("원가에 마진 30%를 붙이려면?", "④번에 원가와 30을 넣고 ‘올리면’ 값을 보세요. 판매가 기준 마진율 30%를 원한다면 원가 ÷ 0.7로 계산해야 합니다."),
("소수점은 몇 자리까지 나오나요?", "소수점 넷째 자리까지 보여 드려요."),
],
"related": ["vat", "loan-interest", "pyeong"],
},
# ---------------------------------------------------------------- 만 나이
{
"slug": "age", "tool": "age", "group": "날짜 · 나이",
"name": "만 나이 계산기", "short": "만 나이·연 나이·다음 생일",
"title": "만 나이 계산기 - 생년월일로 만 나이·연 나이·세는 나이 계산",
"h1": "만 나이 계산기",
"desc": "생년월일만 넣으면 오늘 기준 만 나이, 연 나이, 예전 세는 나이와 태어난 지 며칠째인지, 다음 생일까지 남은 날을 계산합니다.",
"lead": "2023년 6월부터 법적·행정적 나이는 만 나이로 통일됐어요. 생년월일만 넣어 보세요.",
"form": """<div class="row"><label class="f"><span class="t">생년월일</span><input id="birth" type="date" value="1990-05-15"></label>
<label class="f"><span class="t">기준일 (기본: 오늘)</span><input id="base" type="date" data-today></label></div>""",
"content": """<h2>만 나이 통일, 무엇이 바뀌었나</h2>
<p>2023년 6월 28일부터 민법과 행정기본법이 개정되어, 법령·계약·공문서에 나오는 나이는 따로 정하지 않으면 <b>만 나이</b>로 봐요. 태어난 날 0살에서 시작해 생일이 지날 때마다 한 살씩 더합니다.</p>
<h2>세 가지 나이 셈법</h2>
<table><thead><tr><th>구분</th><th>계산 방법</th></tr></thead><tbody>
<tr><td>만 나이</td><td>올해 연도 − 출생 연도, 생일이 안 지났으면 −1</td></tr>
<tr><td>연 나이</td><td>올해 연도 − 출생 연도</td></tr>
<tr><td>세는 나이</td><td>올해 연도 − 출생 연도 + 1 (예전 관습)</td></tr></tbody></table>
<h2>아직 연 나이를 쓰는 경우</h2>
<p>만 나이 통일 뒤에도 일부 법은 연 나이를 그대로 써요. 청소년보호법(술·담배 구매 기준), 병역법(입영 대상), 초·중등교육법(취학 연령) 등이 대표적입니다. 생일과 상관없이 같은 해에 태어난 사람이 같은 시점에 기준을 맞도록 하기 위해서예요.</p>
<h2>2월 29일생은?</h2>
<p>평년에는 2월 29일이 없어서, 이 계산기는 2월 28일이 지난 3월 1일에 한 살 더해요. 민법의 기간 계산 원칙(해당 날짜가 없으면 그 달의 말일에 기간이 끝남)을 따른 것입니다.</p>""",
"faq": [
("만 나이는 생일 당일에 한 살 더하나요?", "네, 생일 당일부터 한 살 많아져요."),
("나이 제한이 있는 공고나 보험은 어떤 나이를 쓰나요?", "따로 정하지 않았다면 만 나이예요. 보험은 상품마다 ‘보험나이’를 따로 정하기도 하니 약관을 확인하세요."),
("태어난 지 100일, 1000일은 어떻게 계산해요?", "날짜 계산기에서 생일을 시작일로 넣고 ‘시작일 포함’을 켜면 바로 알 수 있어요."),
],
"related": ["date-calculator", "severance-pay", "text-counter"],
},
# ---------------------------------------------------------------- 날짜
{
"slug": "date-calculator", "tool": "dday", "group": "날짜 · 나이",
"name": "날짜 계산기 · 디데이", "short": "D-day, 두 날짜 사이, 100일",
"title": "날짜 계산기 - 디데이(D-day), 두 날짜 사이 일수, 100일·1000일 계산",
"h1": "날짜 계산기 · 디데이(D-day)",
"desc": "두 날짜 사이가 며칠인지, 오늘부터 D-day가 며칠 남았는지, 기념일 100일·1000일이 언제인지 시작일 포함 여부까지 골라 계산합니다.",
"lead": "시험·여행·기념일까지 며칠 남았는지, 몇 일 뒤가 언제인지 바로 알려 드려요.",
"form": """<div class="row"><label class="f"><span class="t">시작일 (기본: 오늘)</span><input id="from" type="date" data-today></label>
<label class="f"><span class="t">목표일</span><input id="to" type="date" value="2027-01-01"></label></div>
<label class="f"><span class="t">시작일로부터 며칠 뒤? (예: 100)</span><input id="ndays" type="text" inputmode="numeric" value="100"></label>
<label class="chk"><input id="inc" type="checkbox"> 시작일을 1일로 셈 (기념일·태어난 날 계산)</label>""",
"content": """<h2>‘시작일 포함’은 언제 켜나요?</h2>
<p>연애 기념일이나 아기가 태어난 지 100일처럼 <b>첫날을 1일로 세는 경우</b>에는 시작일 포함을 켜세요. 시험까지 며칠 남았는지(D-day)처럼 날짜 차이를 볼 때는 끄면 됩니다.</p>
<h2>예시</h2>
<table><tbody>
<tr><td>2026년 3월 1일부터 100일 (시작일 포함)</td><td>2026년 6월 8일</td></tr>
<tr><td>2026년 1월 1일 ~ 12월 31일</td><td>364일 (포함하면 365일)</td></tr></tbody></table>
<h2>D-day 표기</h2>
<p>목표일이 미래면 D-남은 날, 오늘이면 D-Day, 지났으면 D+지난 날로 표시해요. 음수를 넣으면 며칠 ‘전’ 날짜도 계산할 수 있어요.</p>
<h2>계약 기간·만료일 계산</h2>
<p>근로계약, 임대차, 보험처럼 기간이 중요한 경우에는 각 법이나 계약서에서 정한 기간 계산 방식(초일 산입 여부 등)이 우선해요. 중요한 날짜는 계약서 문구를 꼭 함께 확인하세요.</p>""",
"faq": [
("100일 잔치는 태어난 날을 포함하나요?", "네, 태어난 날을 1일로 세는 게 일반적이에요. ‘시작일 포함’을 켜고 100을 넣으면 됩니다."),
("주말을 뺀 영업일도 계산되나요?", "지금은 달력 날짜 기준이에요. 공휴일은 해마다 바뀌어서 영업일 계산은 포함하지 않았습니다."),
("과거 날짜도 계산되나요?", "네. 목표일을 과거로 넣으면 D+로, 며칠 뒤 칸에 음수를 넣으면 그만큼 전 날짜가 나와요."),
],
"related": ["age", "severance-pay", "text-counter"],
},
# ---------------------------------------------------------------- 글자수
{
"slug": "text-counter", "tool": "text", "group": "생활 · 단위",
"name": "글자수 세기", "short": "공백 포함·제외, 바이트",
"title": "글자수 세기 - 자기소개서 글자수 공백 포함·제외·바이트 계산",
"h1": "글자수 세기",
"desc": "자기소개서·리포트·블로그 글의 글자수를 공백 포함, 공백 제외, 바이트(한글 2바이트·UTF-8 3바이트), 단어 수, 줄 수로 바로 셉니다.",
"lead": "글을 붙여 넣으면 바로 세어 드려요. 입력한 글은 이 기기 안에서만 계산되고 어디에도 저장·전송되지 않아요.",
"form": """<label class="f"><span class="t">글 입력</span><textarea id="text" placeholder="여기에 글을 붙여 넣으세요."></textarea></label>""",
"content": """<h2>공백 포함? 제외? 기준부터 확인하세요</h2>
<p>채용 사이트마다 글자수 기준이 달라요. ‘공백 포함 1,000자’라면 띄어쓰기와 줄바꿈까지 세고, ‘공백 제외’라면 글자만 셉니다. 일부 기관은 <b>바이트(byte)</b> 기준을 쓰는데, 이때 한글 한 글자는 보통 2바이트, 영문·숫자·띄어쓰기는 1바이트예요.</p>
<h2>바이트 기준이 두 가지인 이유</h2>
<table><thead><tr><th>기준</th><th>한글 1자</th><th>쓰이는 곳</th></tr></thead><tbody>
<tr><td>한글 2바이트</td><td>2byte</td><td>예전 방식의 채용·공공 시스템, 문자메시지</td></tr>
<tr><td>UTF-8</td><td>3byte</td><td>요즘 웹사이트·데이터베이스</td></tr></tbody></table>
<p>어느 쪽인지 안내가 없다면 공백 포함 글자수로 맞추고, 제출 화면에서 마지막으로 한 번 더 확인하세요.</p>
<h2>글자수 맞추는 요령</h2>
<p>제한의 90~100%를 채우는 게 무난해요. 줄여야 한다면 ‘~하는 것’, ‘~할 수 있었습니다’ 같은 군더더기 표현과 같은 뜻을 반복한 문장을 먼저 줄이세요. 문자메시지는 보통 90바이트(한글 45자)를 넘으면 장문(LMS)으로 바뀝니다.</p>""",
"faq": [
("입력한 글이 저장되나요?", "아니요. 계산은 브라우저 안에서만 이뤄지고 글은 서버로 보내지 않아요. 창을 닫으면 사라집니다."),
("이모지는 몇 글자로 세나요?", "보이는 그대로 1글자로 세요. 다만 일부 이모지는 여러 문자가 합쳐진 것이라 2자 이상으로 셀 수도 있어요."),
("줄바꿈도 글자수에 들어가나요?", "공백 포함 글자수에는 들어가고, 공백 제외에는 빠져요."),
],
"related": ["date-calculator", "percent", "age"],
},
# ---------------------------------------------------------------- 평수
{
"slug": "pyeong", "tool": "pyeong", "group": "생활 · 단위",
"name": "평수 계산기", "short": "㎡ ↔ 평 변환",
"title": "평수 계산기 - 제곱미터(㎡)를 평으로, 평을 ㎡로 변환",
"h1": "평수 계산기 (㎡ ↔ 평)",
"desc": "제곱미터(㎡)를 평으로, 평을 제곱미터로 바로 바꿉니다. 1평 = 3.3058㎡. 아파트 전용면적·공급면적 차이도 설명합니다.",
"lead": "둘 중 아무 칸에나 숫자를 넣으면 반대쪽이 바로 바뀌어요.",
"form": """<div class="row"><label class="f"><span class="t">제곱미터 (㎡)</span><input id="m2" type="text" inputmode="decimal" value="84"></label>
<label class="f"><span class="t">평</span><input id="py" type="text" inputmode="decimal"></label></div>""",
"content": """<h2>계산 공식</h2>
<div class="formula">1평 = 400 ÷ 121 ㎡ ≈ 3.3058㎡<br>평 = ㎡ ÷ 3.3058, ㎡ = 평 × 3.3058</div>
<h2>자주 찾는 면적</h2>
<table><thead><tr><th>㎡</th><th>평</th></tr></thead><tbody>
<tr><td>59㎡</td><td>약 17.8평</td></tr><tr><td>84㎡</td><td>약 25.4평</td></tr>
<tr><td>99㎡</td><td>약 30평</td></tr><tr><td>114㎡</td><td>약 34.5평</td></tr></tbody></table>
<h2>‘84㎡인데 왜 34평이라고 하나요?’</h2>
<p>아파트 분양 면적의 84㎡는 실제로 사는 <b>전용면적</b>이에요. 흔히 말하는 ‘34평형’은 계단·복도 같은 주거공용면적을 더한 <b>공급면적</b>(약 110~115㎡)을 평으로 바꾼 숫자입니다. 그래서 전용 84㎡ ≈ 25평인데도 34평형이라고 불러요.</p>
<p>2007년부터 법정 계량 단위는 ㎡이고, 광고나 계약서에는 ㎡로 적어야 합니다. 평은 일상에서 감을 잡기 위한 참고 단위로 쓰세요.</p>""",
"faq": [
("1평은 정확히 몇 ㎡인가요?", "1평은 사방 6자(약 1.818m) 정사각형으로, 400/121㎡ ≈ 3.305785㎡예요."),
("전용면적과 공급면적, 무엇으로 비교해야 하나요?", "실제로 쓰는 공간은 전용면적이에요. 단지마다 공용면적 비율이 달라서 집 크기를 비교할 때는 전용면적을 보세요."),
("오피스텔은 왜 같은 평형인데 좁아 보이나요?", "오피스텔은 계약면적(전용+공용+기타공용)으로 표시하는 경우가 많아 전용률이 낮아요."),
],
"related": ["percent", "loan-interest", "text-counter"],
},
# ---------------------------------------------------------------- 연말정산
{
"slug": "year-end-tax", "tool": "yeartax", "group": "돈 · 금융",
"name": "연말정산 환급 계산기", "short": "2026년 귀속 예상 환급액·추가 납부액",
"title": "연말정산 환급 계산기 2026년 귀속 - 예상 환급액·결정세액 미리 계산",
"h1": "연말정산 환급 계산기 (2026년 귀속)",
"desc": "총급여, 이미 낸 소득세, 부양가족, 카드 사용액, 연금저축, 월세, 의료비를 넣으면 2027년 1~2월 연말정산 예상 환급액과 결정세액을 계산합니다. 2026년 귀속 세법 기준.",
"lead": "2027년 1~2월에 하는 연말정산(2026년 귀속)에서 얼마를 돌려받을지, 더 낼지 미리 알아봐요.",
"form": """<label class="f"><span class="t">총급여 (원, 연봉에서 비과세 수당을 뺀 금액)</span><input id="salary" class="money" type="text" inputmode="numeric" value="50000000"></label>
<label class="f"><span class="t">이미 낸 소득세 (원, 1년 합계 · 지방소득세 제외)</span><input id="paid" class="money" type="text" inputmode="numeric" value="2700000"></label>
<div class="row"><label class="f"><span class="t">기본공제 인원 (본인 포함)</span><input id="people" type="text" inputmode="numeric" value="1"></label>
<label class="f"><span class="t">기본공제 받는 자녀 수</span><input id="kids" type="text" inputmode="numeric" value="0"></label></div>
<label class="f"><span class="t">자녀세액공제 대상 자녀 수 (2026년 귀속은 만 9세 이상)</span><input id="childCredit" type="text" inputmode="numeric" value="0"></label>
<div class="row"><label class="f"><span class="t">국민연금 낸 금액 (연간)</span><input id="pension" class="money" type="text" inputmode="numeric" value="2375000"></label>
<label class="f"><span class="t">건강·장기요양·고용보험 (연간)</span><input id="health" class="money" type="text" inputmode="numeric" value="2483700"></label></div>
<button type="button" class="btn-sub" id="estimate">보험료 모르면 총급여로 대략 채우기</button>
<div class="row"><label class="f"><span class="t">신용카드 사용액 (연간)</span><input id="credit" class="money" type="text" inputmode="numeric" value="15000000"></label>
<label class="f"><span class="t">체크카드·현금영수증 (연간)</span><input id="debit" class="money" type="text" inputmode="numeric" value="5000000"></label></div>
<details class="more-in"><summary>추가 공제 항목 넣기 (연금저축·월세·의료비 등)</summary>
<div class="row"><label class="f"><span class="t">연금저축 + IRP 납입액</span><input id="pensionSave" class="money" type="text" inputmode="numeric" value="0"></label>
<label class="f"><span class="t">월세 (연간, 무주택 세대주)</span><input id="rent" class="money" type="text" inputmode="numeric" value="0"></label></div>
<div class="row"><label class="f"><span class="t">보장성 보험료</span><input id="insurance" class="money" type="text" inputmode="numeric" value="0"></label>
<label class="f"><span class="t">의료비</span><input id="medical" class="money" type="text" inputmode="numeric" value="0"></label></div>
<div class="row"><label class="f"><span class="t">교육비</span><input id="edu" class="money" type="text" inputmode="numeric" value="0"></label>
<label class="f"><span class="t">기부금</span><input id="donation" class="money" type="text" inputmode="numeric" value="0"></label></div>
</details>""",
"content": """<h2>이 계산기로 알 수 있는 것</h2>
<p>회사에서 매달 떼 간 소득세(원천징수)와, 1년 소득으로 다시 계산한 실제 세금(결정세액)을 비교해 <b>돌려받을 돈(환급)</b>이나 <b>더 낼 돈(추가 납부)</b>을 대략 알려 드려요. 근로소득만 있는 직장인을 기준으로 2026년 귀속 소득세법에 맞춰 계산합니다.</p>
<h2>계산 순서</h2>
<div class="formula">근로소득금액 = 총급여 − 근로소득공제<br>
과세표준 = 근로소득금액 − 인적공제(1명당 150만 원) − 국민연금 − 건강·고용보험료 − 신용카드 등 소득공제<br>
산출세액 = 과세표준 × 세율 − 누진공제<br>
결정세액 = 산출세액 − 근로소득세액공제 − 자녀·연금계좌·월세·특별세액공제<br>
환급액 = (이미 낸 소득세 − 결정세액) × 1.1 (지방소득세 10% 포함)</div>
<h2>소득세 세율 (과세표준 기준)</h2>
<table><thead><tr><th>과세표준</th><th>세율</th><th>누진공제</th></tr></thead><tbody>
<tr><td>1,400만 원 이하</td><td>6%</td><td>-</td></tr>
<tr><td>5,000만 원 이하</td><td>15%</td><td>126만 원</td></tr>
<tr><td>8,800만 원 이하</td><td>24%</td><td>576만 원</td></tr>
<tr><td>1억 5,000만 원 이하</td><td>35%</td><td>1,544만 원</td></tr>
<tr><td>3억 원 이하</td><td>38%</td><td>1,994만 원</td></tr>
<tr><td>5억 원 이하</td><td>40%</td><td>2,594만 원</td></tr>
<tr><td>10억 원 이하</td><td>42%</td><td>3,594만 원</td></tr>
<tr><td>10억 원 초과</td><td>45%</td><td>6,594만 원</td></tr></tbody></table>
<h2>2026년 귀속에서 달라진 점</h2>
<ul><li><b>자녀세액공제 나이:</b> 만 8세 이상에서 만 9세 이상으로 올랐어요. 금액은 1명 25만 원, 2명 55만 원, 3명 이상은 55만 원에 셋째부터 1명당 40만 원씩 더해요. 2017년생은 경과 규정이 있어 따로 확인이 필요해요.</li>
<li><b>신용카드 공제 한도:</b> 총급여 7천만 원 이하면 기본 300만 원에 자녀 1명당 50만 원(최대 100만 원), 7천만 원 초과면 250만 원에 자녀 1명당 25만 원(최대 50만 원)이 더해져요.</li>
<li><b>그 밖에:</b> 초등 1~2학년 예체능 학원비가 교육비 공제 대상이 되고, 6세 이하 보육수당 비과세가 자녀 1명당 월 20만 원으로 바뀌었어요.</li></ul>
<h2>주요 공제 기준</h2>
<ul><li><b>신용카드 등:</b> 총급여의 25%를 넘게 쓴 금액부터 신용카드 15%, 체크카드·현금영수증 30%를 공제해요. 전통시장·대중교통 추가 공제는 이 계산기에 넣지 않았어요.</li>
<li><b>연금저축·IRP:</b> 합계 900만 원(연금저축만은 600만 원)까지, 총급여 5,500만 원 이하 15%, 넘으면 12%를 세금에서 빼요.</li>
<li><b>월세:</b> 총급여 8,000만 원 이하 무주택 세대주가 연 1,000만 원까지, 5,500만 원 이하 17%, 넘으면 15%를 공제받아요.</li>
<li><b>의료비:</b> 총급여의 3%를 넘게 쓴 금액의 15%. 본인·65세 이상·장애인·6세 이하 외 가족 의료비는 연 700만 원 한도예요.</li>
<li><b>표준세액공제:</b> 보험료·의료비·교육비·기부금 같은 특별공제와 월세 공제를 받지 않으면 13만 원을 대신 빼 줘요. 계산기는 둘 중 세금이 적은 쪽을 고릅니다.</li></ul>
<h2>예시</h2>
<p>총급여 5,000만 원 1인 가구, 국민연금·건강보험 등 약 486만 원, 신용카드 1,500만 원·체크카드 500만 원을 쓴 경우 결정세액은 약 <b>250만 원</b>(지방세 별도)이에요. 같은 조건에서 부양가족 4명(자녀 2명 중 1명 자녀세액공제 대상)이면 약 158만 원으로 줄어요.</p>
<h2>정확도에 대해</h2>
<p>실제 연말정산은 회사 급여 자료와 홈택스 간소화 자료로 계산하며, 장애인·경로우대 추가공제, 주택자금, 전통시장·대중교통 추가 공제, 중소기업 취업자 감면 등은 이 계산기에 들어 있지 않아요. 결과는 <b>참고용 예상치</b>이고, 정확한 금액은 회사 연말정산 결과나 홈택스 ‘연말정산 미리보기’로 확인하세요.</p>
<p class="small">기준: 소득세법(2026년 귀속), 국세청 연말정산 안내. 세법이 바뀌면 고쳐 둡니다.</p>""",
"faq": [
("‘이미 낸 소득세’는 어디서 보나요?", "매달 급여명세서의 소득세(지방소득세 제외)를 1년 치 더한 금액이에요. 회사에서 받는 근로소득 원천징수영수증의 ‘기납부세액’ 소득세 칸에도 나와요."),
("총급여는 연봉과 같은가요?", "연봉에서 식대(월 20만 원까지) 같은 비과세 수당을 뺀 금액이에요. 원천징수영수증의 ‘총급여’ 칸을 보면 정확해요."),
("맞벌이면 부양가족을 누구에게 올리는 게 좋나요?", "보통 세율이 높은(소득이 많은) 쪽에 올리면 인적공제 효과가 커요. 다만 의료비처럼 총급여의 3%를 넘어야 하는 항목은 소득이 적은 쪽이 유리할 수 있어 각각 넣어 비교해 보세요."),
("환급은 언제 들어오나요?", "회사가 2월에 연말정산을 마치면 보통 2~3월 급여에 더해져 들어와요. 회사마다 다르니 인사팀 안내를 확인하세요."),
],
"related": ["hourly-wage", "unemployment-benefit", "percent"],
},
# ---------------------------------------------------------------- 실업급여
{
"slug": "unemployment-benefit", "tool": "unemp", "group": "일 · 급여",
"name": "실업급여 계산기", "short": "구직급여 하루 금액과 받는 기간",
"title": "실업급여 계산기 2026·2027 - 구직급여 1일 금액·수급 기간·총액",
"og_title": "실업급여 계산기 2026·2027 | 셈터",
"og_desc": "2027년 최저임금 10,700원 반영. 이직일 기준 하한액 2026년 66,048원 → 2027년 68,480원. 퇴직 전 3개월 임금으로 1일 구직급여·수급기간·총액을 바로 계산하세요.",
"og_image": "unemployment-benefit/og-unemployment-2027.png",
"og_alt": "셈터 실업급여 계산기 — 2026년 66,048원, 2027년 68,480원",
"h1": "실업급여 계산기 (구직급여)",
"desc": "마지막 근무일(이직일), 퇴직 전 3개월 임금, 고용보험 가입기간, 나이를 넣으면 2026·2027년 기준 실업급여(구직급여) 1일 금액, 받는 일수, 총 예상 수령액을 계산합니다.",
"lead": "회사를 그만두면 실업급여를 얼마나, 며칠 동안 받는지 바로 계산해요.",
"form": """<label class="f"><span class="t">마지막 근무일 (이직일)</span><input id="last" type="date" value="2026-11-30"></label>
<label class="f"><span class="t">퇴직 전 3개월 임금 총액 (원, 세전)</span><input id="wage3" class="money" type="text" inputmode="numeric" value="9000000"></label>
<fieldset class="hours"><legend>하루 근무시간</legend>
<p class="hnote">단시간 근로(4·6시간)면 하한액이 근무시간에 비례해 줄어요</p>
<div class="hchips" role="group" aria-label="하루 근무시간 빠른 선택">
<button type="button" class="hchip on" data-h="8" aria-pressed="true">8시간<small>풀타임</small></button>
<button type="button" class="hchip" data-h="6" aria-pressed="false">6시간</button>
<button type="button" class="hchip" data-h="4" aria-pressed="false">4시간</button>
</div>
<label class="f hmanual"><span class="t">직접 입력 (시간)</span><input id="dhours" type="text" inputmode="decimal" value="8"></label></fieldset>
<label class="f"><span class="t">고용보험 가입기간 (여러 회사 합산 가능)</span><select id="insured">
<option value="0">1년 미만</option><option value="1">1년 이상 ~ 3년 미만</option><option value="2" selected>3년 이상 ~ 5년 미만</option>
<option value="3">5년 이상 ~ 10년 미만</option><option value="4">10년 이상</option></select></label>
<label class="chk"><input id="senior" type="checkbox"> 퇴사일에 만 50세 이상이거나 장애인이에요</label>""",
"content": """<h2>실업급여를 받을 수 있는 조건</h2>
<ul><li>퇴사 전 18개월 동안 고용보험 가입(피보험단위기간)이 <b>180일 이상</b>이어야 해요.</li>
<li>권고사직, 계약 만료, 폐업처럼 <b>본인 뜻이 아닌 이유</b>로 그만둬야 해요. 자발적 퇴사라도 임금 체불, 통근 곤란 등 법에서 정한 사유가 있으면 받을 수 있어요.</li>
<li>일할 의사와 능력이 있고, 적극적으로 재취업 활동을 해야 해요. 퇴사 다음 날부터 12개월 안에 받아야 하니 고용센터 신청을 미루지 마세요.</li></ul>
<h2>계산 공식</h2>
<div class="formula">1일 평균임금 = 퇴직 전 3개월 임금 총액 ÷ 그 기간 일수<br>
1일 구직급여 = 1일 평균임금 × 60% (상한액과 하한액 사이)<br>
하한액 = 이직일이 속한 해의 최저시급 × 80% × 하루 소정근로시간<br>
총 수령액 = 1일 구직급여 × 소정급여일수</div>
<h2>기준 날짜는 이직일(마지막 근무일)</h2>
<p>실업급여 하한액·상한액은 <b>이직일이 속하는 해</b> 기준이에요. 이직일은 마지막으로 일한 날이고, 신청일이나 자격상실일이 아니에요. 12월 31일에 퇴직하면 자격상실일이 이듬해 1월 1일이어도 2026년 기준(하한 66,048원)이고, 1월 1일에 퇴직해야 2027년 기준(하한 68,480원)이에요.</p>
<h2>연도별 하루 상한액과 하한액 (8시간 기준)</h2>
<table><thead><tr><th>이직일</th><th>하한액</th><th>상한액</th></tr></thead><tbody>
<tr><td>2025년</td><td>64,192원</td><td>66,000원</td></tr>
<tr><td>2026년</td><td>66,048원</td><td>68,100원</td></tr>
<tr><td>2027년</td><td>68,480원</td><td>개정 예정 (현행 68,100원)</td></tr></tbody></table>
<p>하루 8시간 미만으로 일했다면 하한액은 근무시간에 비례해 줄어요. 2026년 기준 6시간이면 49,536원, 4시간이면 33,024원이고, 2027년 기준 6시간이면 51,360원, 4시간이면 34,240원이에요(상한액 68,100원은 그대로).</p>
<p>2027년은 최저시급이 10,700원(고용노동부 고시 제2026-60호)으로 오르면서 하한액 68,480원이 현행 상한액 68,100원보다 커져요. 이럴 땐 고용보험법 제46조 제2항에 따라 하한액을 받아요(하루 8시간 기준). 고용노동부는 상한액을 하한액의 103%로 올리는 시행령 개정안(공고 제2026-446호)을 예고했고, 2026년 12월 22일 기준 아직 공포 전이에요. 시행되면 평균임금이 높은 분은 68,480원보다 더 받을 수 있고, 그때 이 계산기도 고칠게요.</p>
<h2>받는 기간 (소정급여일수)</h2>
<table><thead><tr><th>가입기간</th><th>50세 미만</th><th>50세 이상·장애인</th></tr></thead><tbody>
<tr><td>1년 미만</td><td>120일</td><td>120일</td></tr>
<tr><td>1년 이상 3년 미만</td><td>150일</td><td>180일</td></tr>
<tr><td>3년 이상 5년 미만</td><td>180일</td><td>210일</td></tr>
<tr><td>5년 이상 10년 미만</td><td>210일</td><td>240일</td></tr>
<tr><td>10년 이상</td><td>240일</td><td>270일</td></tr></tbody></table>
<h2>예시</h2>
<p>2026년 11월 30일까지 월 300만 원을 받고 4년 일한 40세라면, 평균임금의 60%(약 59,340원)가 하한액보다 낮아 <b>하루 66,048원 × 180일 = 약 1,189만 원</b>을 받아요. 월 500만 원에 7년 일했다면 상한액이 적용돼 하루 68,100원 × 210일 = 약 1,430만 원이에요.</p>
<p>2027년 1월 1일에 퇴직하면 같은 조건이라도 <b>하루 68,480원 × 180일 = 약 1,233만 원</b>이에요. 2026년 12월 31일 퇴직보다 180일 기준 <b>43만 7,760원</b> 더 받아요. 하루 8시간이면 평균임금이 높아도 하한액 68,480원이 적용되고, 상한액 개정안이 공포되면 금액이 달라질 수 있어요.</p>
<p class="small">기준: 고용보험법 제45~46조·제50조, 고용노동부 최저임금 고시(2026년 10,320원, 2027년 10,700원 · 제2026-60호), 고용노동부 고용보험 제도개편 방안(2026년 9월) 및 시행령 개정안 공고 제2026-446호(2026. 12. 22 기준 공포 전). 실제 지급액은 고용센터 결정을 따릅니다.</p>""",
"faq": [
("자발적으로 그만두면 못 받나요?", "원칙은 못 받아요. 다만 임금 체불, 회사 이전으로 통근이 왕복 3시간 이상, 직장 내 괴롭힘처럼 법에서 정한 정당한 사유가 있으면 받을 수 있어요."),
("한 달에 얼마씩 들어오나요?", "보통 4주(28일)마다 그동안의 실업인정일만큼 들어와요. 2026년 이직·하루 8시간 기준이면 하한액으로 4주에 약 185만 원, 2027년 이직이면 4주에 약 192만 원이에요."),
("아르바이트를 하면 끊기나요?", "수급 중 일한 날이나 번 돈은 반드시 신고해야 해요. 신고하면 그만큼 조정되고, 숨기면 부정수급으로 돌려줘야 하고 추가 징수도 있어요."),
("가입기간은 회사마다 따로 세나요?", "여러 회사에서 고용보험에 가입한 기간을 합칠 수 있어요. 다만 이전에 실업급여를 받았다면 그 전 기간은 빠집니다."),
],
"related": ["severance-pay", "annual-leave", "year-end-tax"],
},
# ---------------------------------------------------------------- 연차
{
"slug": "annual-leave", "tool": "leave", "group": "일 · 급여",
"name": "연차 계산기", "short": "입사일 기준 연차 일수와 연차수당",
"title": "연차 계산기 - 입사일 기준 연차 일수·1년 미만 월차·연차수당 계산",
"h1": "연차 계산기",
"desc": "입사일과 기준일만 넣으면 근로기준법 기준으로 지금 쓸 수 있는 연차 일수, 1년 미만 월차, 근속연수별 연차, 미사용 연차수당을 계산합니다.",
"lead": "입사일만 넣으면 올해 연차가 며칠인지, 다음 연차는 언제 생기는지 알려 드려요.",
"form": """<div class="row"><label class="f"><span class="t">입사일</span><input id="hire" type="date" value="2024-03-04"></label>
<label class="f"><span class="t">기준일 (보통 오늘)</span><input id="base" type="date" data-today></label></div>
<div class="row"><label class="f"><span class="t">1일 통상임금 (원, 선택)</span><input id="dailypay" class="money" type="text" inputmode="numeric" value=""></label>
<label class="f"><span class="t">못 쓴 연차 일수 (선택)</span><input id="unused" type="text" inputmode="decimal" value=""></label></div>""",
"content": """<h2>연차가 생기는 규칙 (근로기준법 제60조)</h2>
<ul><li><b>입사 1년 미만:</b> 한 달을 개근할 때마다 1일씩, 최대 11일이 생겨요. 이 연차는 입사일로부터 1년 안에 써야 해요.</li>
<li><b>1년 근무 후:</b> 1년 동안 80% 이상 출근했다면 15일이 생겨요.</li>
<li><b>3년 이상:</b> 처음 1년을 넘은 뒤 2년마다 1일씩 늘어나 최대 25일까지 생겨요.</li></ul>
<table><thead><tr><th>근속</th><th>연차</th><th>근속</th><th>연차</th></tr></thead><tbody>
<tr><td>1~2년</td><td>15일</td><td>11~12년</td><td>20일</td></tr>
<tr><td>3~4년</td><td>16일</td><td>13~14년</td><td>21일</td></tr>
<tr><td>5~6년</td><td>17일</td><td>15~16년</td><td>22일</td></tr>
<tr><td>7~8년</td><td>18일</td><td>17~18년</td><td>23일</td></tr>
<tr><td>9~10년</td><td>19일</td><td>19~20년</td><td>24일</td></tr>
<tr><td colspan="2"></td><td>21년 이상</td><td>25일</td></tr></tbody></table>
<h2>연차수당</h2>
<div class="formula">미사용 연차수당 = 1일 통상임금 × 못 쓴 연차 일수<br>
1일 통상임금 = 통상 시급 × 하루 소정근로시간 (보통 8시간)</div>
<p>회사가 법에 맞게 연차 사용을 촉진(서면 안내)했는데도 쓰지 않았다면 수당이 없을 수 있어요. 퇴사할 때 남은 연차는 수당으로 정산받습니다.</p>
<h2>예시</h2>
<p>2024년 3월 4일 입사했다면 2025년 3월 4일까지 월차 11일, 그날 15일이 생기고, 2027년 3월 4일(근속 3년)에는 16일이 생겨요. 통상 시급이 12,000원인 사람이 5일을 못 썼다면 연차수당은 12,000원 × 8시간 × 5일 = 48만 원이에요.</p>
<h2>알아 둘 점</h2>
<p>상시 근로자 5명 미만 사업장은 연차 규정이 적용되지 않아요. 회사가 입사일 대신 회계연도(1월 1일) 기준으로 연차를 주기도 하는데, 퇴사할 때는 입사일 기준보다 적게 받지 않도록 정산해야 해요.</p>
<p class="small">기준: 근로기준법 제60조·제61조. 계산기는 입사일 기준, 매달 개근을 가정합니다.</p>""",
"faq": [
("딱 1년 일하고 그만두면 15일을 받나요?", "대법원은 1년 근로를 마친 다음 날까지 근로관계가 이어져야 15일이 생긴다고 봐요. 1년 계약직이 계약 기간만 채우고 끝나면 1년 미만 월차 11일만 받습니다."),
("1년 미만 월차와 1년 후 15일은 따로인가요?", "네, 따로예요. 입사 첫 1년 동안 최대 11일, 1년이 되면 15일이 새로 생겨 2년 동안 최대 26일을 쓸 수 있어요."),
("아르바이트도 연차가 있나요?", "주 15시간 이상 일하고 5인 이상 사업장이면 아르바이트도 연차가 생겨요. 일하는 시간이 짧으면 시간 비례로 줄어요."),
("출근율 80%가 안 되면요?", "1년 출근율이 80% 미만이면 15일 대신 그 해에 개근한 달마다 1일씩 생겨요."),
],
"related": ["severance-pay", "weekly-holiday-pay", "date-calculator"],
},
# ---------------------------------------------------------------- 주휴수당
{
"slug": "weekly-holiday-pay", "tool": "holiday", "group": "일 · 급여",
"name": "주휴수당 계산기", "short": "알바 주휴수당과 주급·월급",
"title": "주휴수당 계산기 2027 - 알바 주휴수당·주급·월급 (최저시급 10,700원)",
"h1": "주휴수당 계산기",
"desc": "시급과 주 근무시간(또는 근무일수와 하루 근무시간)을 넣으면 주휴수당, 주휴수당을 포함한 주급과 월급을 계산합니다. 2026년 최저시급 10,320원, 2027년 10,700원.",
"lead": "알바 시급과 일하는 시간만 넣으면 주휴수당이 얼마인지, 주급·월급이 얼마인지 바로 나와요.",
"form": """<label class="f"><span class="t">시급 (원)</span><input id="amount" class="money" type="text" inputmode="numeric" value="10320"></label>
<fieldset><legend>근무시간 입력 방법</legend><div class="opts">
<label><input type="radio" name="hmode" value="week" checked> 1주 총시간</label>
<label><input type="radio" name="hmode" value="days"> 일수 × 하루 시간</label></div></fieldset>
<label class="f"><span class="t">1주 근무시간 (시간)</span><input id="weekly" type="text" inputmode="decimal" value="20"></label>
<div class="row"><label class="f"><span class="t">주 근무일수</span><input id="days" type="text" inputmode="decimal" value="5"></label>
<label class="f"><span class="t">하루 근무시간</span><input id="hours" type="text" inputmode="decimal" value="4"></label></div>""",
"content": """<h2>주휴수당이란?</h2>
<p>1주에 정해진 근무일을 모두 일하면, 쉬는 날 하루치 임금을 더 받는 제도예요(근로기준법 제55조, 시행령 제30조). 1주 소정근로시간이 <b>15시간 이상</b>이면 아르바이트, 단시간 근로자도 받을 수 있어요.</p>
<h2>계산 공식</h2>
<div class="formula">주휴수당 = (1주 근무시간 ÷ 40) × 8 × 시급<br>
(주 40시간 이상이면 8시간분, 15시간 미만이면 0원)<br>
월급 = 시급 × (1주 근무시간 + 주휴시간) × 365 ÷ 7 ÷ 12</div>
<h2>최저시급 기준 주휴수당</h2>
<table><thead><tr><th>주 근무시간</th><th>2026년 (10,320원)</th><th>2027년 (10,700원)</th></tr></thead><tbody>
<tr><td>15시간</td><td>30,960원</td><td>32,100원</td></tr>
<tr><td>20시간</td><td>41,280원</td><td>42,800원</td></tr>
<tr><td>30시간</td><td>61,920원</td><td>64,200원</td></tr>
<tr><td>40시간</td><td>82,560원</td><td>85,600원</td></tr></tbody></table>
<p>주 40시간을 최저시급으로 일하면 월 209시간 기준 월급이 2026년 2,156,880원, 2027년 <b>2,236,300원</b>이에요.</p>
<h2>받지 못하는 경우</h2>
<ul><li>4주 평균 1주 근무시간이 15시간 미만일 때</li>
<li>그 주에 정해진 근무일에 결근한 날이 있을 때 (지각·조퇴는 결근이 아니에요)</li>
<li>그 주로 근로관계가 끝나 다음 주 근무가 예정되어 있지 않을 때</li></ul>
<p class="small">기준: 근로기준법 제55조, 같은 법 시행령 제30조, 고용노동부 최저임금 고시(2026년 10,320원, 2027년 10,700원).</p>""",
"faq": [
("하루 4시간, 주 5일 일하면 주휴수당은요?", "주 20시간이라 4시간분이에요. 2026년 최저시급이면 41,280원, 2027년이면 42,800원입니다."),
("주휴수당은 월급에 이미 들어 있나요?", "월급제 직장인은 보통 209시간 기준 월급에 주휴수당이 포함돼 있어요. 시급제 아르바이트는 급여명세서에 주휴수당이 따로 적혀 있는지 확인하세요."),
("5인 미만 가게도 줘야 하나요?", "네. 주휴수당은 사업장 규모와 관계없이 적용돼요."),
("근무시간이 주마다 다르면요?", "4주 평균으로 15시간 이상인지 보고, 금액은 그 주 소정근로시간으로 계산해요. 주마다 다르면 주별로 따로 넣어 보세요."),
],
"related": ["hourly-wage", "annual-leave", "unemployment-benefit"],
},
# ---------------------------------------------------------------- 인터넷 속도 측정
{
"slug": "internet-speed", "tool": "speed", "group": "생활 · 단위", "custom": True, "scripts": "speed",
"category": "UtilitiesApplication",
"name": "인터넷 속도 측정", "short": "와이파이·셀룰러 속도 비교",
"title": "인터넷 속도 측정 - 와이파이·LTE·5G 다운로드·업로드·핑 테스트",
"h1": "인터넷 속도 측정 (와이파이·셀룰러)",
"desc": "버튼 한 번으로 인터넷 다운로드·업로드 속도와 핑, 지터를 잽니다. 와이파이와 셀룰러(LTE·5G) 기록을 이 기기에 따로 모아 비교해 드려요. 설치·가입 없이 무료.",
"lead": "지금 쓰는 연결을 고르고 측정 시작을 누르세요. 휴대폰 브라우저는 와이파이인지 셀룰러인지 알려 주지 않아서 직접 골라야 기록이 제대로 나뉘어요.",
"form": """<div class="card sp">
<fieldset><legend>지금 연결된 네트워크</legend><div class="sp-type">
<label><input type="radio" name="net" value="wifi" checked><span>와이파이</span></label>
<label><input type="radio" name="net" value="cell"><span>셀룰러 (LTE·5G)</span></label></div></fieldset>
<p class="sp-warn" id="cellwarn" hidden>셀룰러로 재면 휴대폰 데이터가 쓰여요. 빠른 5G에서는 한 번에 최대 약 260MB까지 쓸 수 있으니, 데이터가 넉넉하지 않다면 와이파이에서 재세요.</p>
<div class="sp-live"><div class="sp-num"><b id="live">0</b><span>Mbps</span></div>
<div class="sp-phase" id="phase">측정 시작을 누르면 25초쯤 걸려요</div>
<div class="sp-bar"><i id="bar"></i></div></div>
<button class="btn" id="go" type="button">측정 시작</button>
<div id="result" aria-live="polite" hidden></div>
</div>
<div class="card"><h2 class="sp-h">내 측정 기록</h2><div id="hist"></div>
<button class="btn-sub" id="clear" type="button" hidden>기록 지우기</button>
<noscript><p class="warn">속도 측정은 자바스크립트를 켜야 쓸 수 있어요.</p></noscript></div>""",
"content": """<h2>숫자 읽는 법</h2>
<table><thead><tr><th>항목</th><th>뜻</th><th>좋은 값</th></tr></thead><tbody>
<tr><td>다운로드</td><td>영상·웹페이지·파일을 받는 속도</td><td>클수록 좋음</td></tr>
<tr><td>업로드</td><td>사진·영상 올리기, 화상 통화에서 내 화면을 보내는 속도</td><td>클수록 좋음</td></tr>
<tr><td>핑</td><td>신호가 서버에 갔다 오는 시간</td><td>작을수록 좋음 (게임·통화에 중요)</td></tr>
<tr><td>지터</td><td>핑이 들쭉날쭉한 정도</td><td>작을수록 끊김이 적음</td></tr></tbody></table>
<p>Mbps는 1초에 보내는 메가비트(Mb) 수예요. 파일 크기에 쓰는 MB(메가바이트)는 8배 크니, 100Mbps면 1초에 약 12.5MB를 받는다는 뜻이에요.</p>
<h2>이 정도면 충분할까요?</h2>
<p>넷플릭스는 한 화면 기준으로 HD(720p) 3Mbps, 풀HD(1080p) 5Mbps, 4K 15Mbps 이상을 권장해요(넷플릭스 고객센터, 2026년 확인). 집에서 여러 사람이 동시에 보면 그만큼 더 필요해요. 게임이나 화상 통화는 속도보다 핑과 지터가 더 중요해서, 핑이 낮고 지터가 작을수록 끊김이 적어요.</p>
<h2>와이파이가 느릴 때 해 볼 것</h2>
<ul><li>공유기와 가까운 곳에서 다시 재 보세요. 벽과 거리에 따라 속도가 크게 떨어져요.</li>
<li>공유기에 5GHz 와이파이가 있다면 그쪽에 연결하세요. 2.4GHz보다 보통 훨씬 빨라요.</li>
<li>공유기와 모뎀을 껐다 켜 보세요.</li>
<li>같은 자리에서 셀룰러로도 재 보면 와이파이 문제인지 인터넷 회선 문제인지 가늠할 수 있어요.</li>
<li>가입한 요금제 속도(예: 500M, 1G)보다 늘 크게 낮다면 통신사 고객센터에 속도 점검을 요청할 수 있어요.</li></ul>
<h2>어떻게 재나요?</h2>
<p>Cloudflare가 공개한 측정 서버(speed.cloudflare.com) 중 가장 가까운 곳을 써요. 측정 앱들처럼 연결 여러 개를 동시에 열어 와이파이는 약 10초, 셀룰러는 약 8초 동안 데이터를 받고 보낸 뒤, 연결이 빨라지는 처음 1.5초는 빼고 평균 속도를 계산해요. 핑은 빈 요청을 16번 보내 오가는 시간의 중앙값이고, 지터는 그 값이 얼마나 들쭉날쭉한지예요. 셀룰러를 고르면 데이터를 아끼려고 받는 양을 최대 약 200MB, 보내는 양을 최대 약 60MB로 제한해요. 측정이 끝나면 어느 도시의 서버로 쟀는지도 보여 드려요.</p>
<p>측정 결과는 이 기기의 브라우저에만 저장되고 셈터 서버로 보내지 않아요. 다만 측정하는 동안 Cloudflare 서버와 데이터를 주고받기 때문에, 일반 웹사이트에 접속할 때처럼 Cloudflare가 접속 IP 주소 등을 받게 됩니다.</p>""",
"faq": [
("와이파이인지 셀룰러인지 왜 직접 골라야 하나요?", "아이폰 사파리 등 대부분의 휴대폰 브라우저는 보안상 지금 연결 종류를 웹사이트에 알려 주지 않아요. 직접 고르면 기록이 와이파이와 셀룰러로 나뉘어 비교할 수 있어요."),
("한 번 재는 데 데이터를 얼마나 쓰나요?", "연결 속도에 따라 달라요. 느린 연결은 몇 MB면 끝나고, 빠른 와이파이는 수백 MB까지 쓸 수 있어요. 셀룰러를 고르면 최대 약 260MB로 줄여서 재요. 측정이 끝나면 실제로 쓴 양을 보여 드려요."),
("기록은 어디에 저장되나요?", "이 휴대폰(또는 컴퓨터)의 브라우저 안에만 저장돼요. 브라우저 기록을 지우거나 다른 기기에서 열면 보이지 않아요."),
("결과가 잴 때마다 다른데 정상인가요?", "네. 같은 장소라도 그 순간 쓰는 사람 수, 신호 세기, 다른 앱의 다운로드에 따라 달라져요. 두세 번 재서 평균을 보세요."),
("다른 측정 앱과 숫자가 왜 다른가요?", "앱마다 쓰는 서버와 방식이 달라서예요. 측정 앱은 보통 내가 쓰는 통신사 안의 아주 가까운 서버를 골라 핑이 더 낮게 나와요. 셈터는 Cloudflare의 가장 가까운 서버로 재기 때문에 통신사에 따라 핑이 몇~수십 ms 더 높게 나올 수 있어요. 다운로드·업로드는 같은 자리에서 연달아 재면 보통 비슷한 범위로 나와요."),
("요금제는 1기가인데 왜 그만큼 안 나오나요?", "요금제 속도는 최대 속도예요. 와이파이는 공유기 성능·거리·벽, 휴대폰의 와이파이 규격에 따라 더 낮게 나오는 경우가 많아요. 유선으로 연결한 컴퓨터에서 재면 회선 속도에 더 가깝게 나와요."),
],
"related": ["text-counter", "percent", "pyeong"],
},
]

INDEX = {
"title": "연말정산·실업급여·대출이자·퇴직금 계산기와 인터넷 속도 측정",
"h1": "자주 쓰는 생활 계산기, 한곳에",
"desc": "연말정산 환급, 실업급여, 연차, 주휴수당, 대출 이자, 예금·적금 이자, 퇴직금, 시급·월급, 부가세, 만 나이, 디데이 계산기와 인터넷 속도 측정을 무료로. 회원가입·설치 없이 바로 계산하세요.",
"lead": "가입도 설치도 없이, 휴대폰에서 바로 계산하세요. 연말정산·대출·퇴직금처럼 자주 쓰는 계산을 한 번에 모았어요.",
"groups": ["돈 · 금융", "일 · 급여", "날짜 · 나이", "생활 · 단위"],
"content": """<h2>셈터는 이런 곳이에요</h2>
<p>대출 상환액, 예금 이자처럼 자주 필요하지만 매번 공식을 찾기 번거로운 계산을 모아 둔 무료 계산기 모음이에요. 각 계산기 페이지에는 계산 공식과 예시, 자주 묻는 질문을 함께 정리해 결과가 왜 그렇게 나오는지도 이해할 수 있게 했습니다.</p>
<p>모든 계산은 여러분의 브라우저 안에서 이뤄지고, 입력한 숫자나 글은 서버로 보내지 않아요.</p>""",
}


def _about(cfg):
    return """<p>셈터는 일상에서 자주 쓰는 금융·생활 계산을 쉽고 빠르게 할 수 있도록 만든 무료 계산기 모음 사이트입니다.</p>
<h2>만든 이유</h2><p>대출 이자, 예·적금 만기액, 퇴직금처럼 중요한 숫자를 확인하려면 공식을 찾아 엑셀을 열거나, 광고가 가득한 앱을 깔아야 하는 경우가 많았어요. 셈터는 휴대폰 브라우저에서 설치 없이 바로 쓰고, 계산 방법까지 한 페이지에서 이해할 수 있도록 만들었습니다.</p>
<h2>원칙</h2><ul><li>모든 계산은 브라우저 안에서만 처리하고, 입력값을 저장하거나 전송하지 않습니다.</li>
<li>계산 공식과 기준(법령·제도)을 각 페이지에 밝힙니다.</li>
<li>제도가 바뀌면 내용을 고치고 최종 확인일을 표시합니다.</li></ul>
<h2>유의 사항</h2><p>계산 결과는 이해를 돕기 위한 참고용입니다. 실제 대출 상환액, 이자, 퇴직금 등은 금융회사·회사·관계 기관의 안내가 우선합니다.</p>
<p>잘못된 내용이나 필요한 계산기가 있다면 <a href="/contact/">문의</a>로 알려 주세요.</p>"""


def _privacy(cfg):
    email = cfg.get("contact_email") or ""
    contact = ('<a href="mailto:%s">%s</a>' % (email, email)) if email else '<a href="/contact/">문의 페이지</a>'
    return """<p>셈터(이하 ‘사이트’)는 이용자의 개인정보를 소중히 여기며, 「개인정보 보호법」 등 관련 법령을 지킵니다. 이 방침은 %s부터 적용됩니다.</p>
<h2>1. 수집하는 개인정보</h2><p>사이트는 회원가입이 없으며 이름, 연락처 등 개인을 식별하는 정보를 직접 수집하지 않습니다. 계산기에 입력한 숫자와 글은 이용자의 브라우저 안에서만 처리되고 서버로 전송되거나 저장되지 않습니다.</p>
<p>인터넷 속도 측정 페이지는 측정을 위해 Cloudflare의 공개 측정 서버(speed.cloudflare.com)와 데이터를 주고받으며, 이 과정에서 Cloudflare가 접속 IP 주소 등 일반적인 접속 정보를 받습니다. 측정 결과와 기록은 이용자 기기의 브라우저 저장소에만 보관되고 사이트 운영자에게 전송되지 않으며, 페이지의 ‘기록 지우기’로 언제든 지울 수 있습니다.</p>
<h2>2. 자동으로 수집되는 정보와 쿠키</h2><p>사이트 운영과 광고 제공 과정에서 방문 기록, 브라우저 종류, 기기 정보, IP 주소, 쿠키 등이 자동으로 생성·수집될 수 있습니다.</p>
<h2>3. 광고와 제3자 쿠키</h2><p>사이트는 Google AdSense 등 제3자 광고 서비스를 이용할 수 있습니다.</p>
<ul><li>Google을 포함한 제3자 광고 사업자는 쿠키를 사용하여 이용자가 이 사이트나 다른 웹사이트를 방문한 기록을 바탕으로 광고를 게재합니다.</li>
<li>Google은 광고 쿠키를 사용하여 이용자의 이 사이트 및 다른 사이트 방문 기록을 바탕으로 이용자에게 맞춤 광고를 제공할 수 있습니다.</li>
<li>쿠팡 파트너스 상품 영역은 쿠팡(주)이 제공하며, 쿠팡이 상품 추천과 구매 확인을 위해 쿠키를 사용할 수 있습니다.</li>
<li>이용자는 <a href="https://adssettings.google.com" rel="nofollow">Google 광고 설정</a>에서 맞춤 광고를 해제할 수 있으며, <a href="https://www.aboutads.info/choices/" rel="nofollow">aboutads.info</a>에서 다른 제3자 사업자의 맞춤 광고 쿠키 사용을 해제할 수 있습니다.</li>
<li>Google이 데이터를 사용하는 방식은 <a href="https://policies.google.com/technologies/partner-sites" rel="nofollow">Google 파트너 사이트 정책</a>에서 확인할 수 있습니다.</li></ul>
<h2>4. 방문 통계(Google Analytics 4)</h2><p>사이트 개선을 위해 방문자 수 확인에 Google Analytics 4(측정 ID G-KHGJPR4GH3)를 사용합니다. 페이지 조회·유입 경로·대략적인 접속 지역 같은 집계 데이터만 수집하며, 사이트 운영자는 이를 개인을 식별하는 목적으로 사용하지 않습니다. Google의 처리 방식은 <a href="https://policies.google.com/privacy/partners" rel="nofollow">Google 파트너 사이트 개인정보 안내</a>에서 확인할 수 있고, <a href="https://tools.google.com/dlpage/gaoptout" rel="nofollow">Google 애널리틱스 차단 브라우저 부가기능</a>으로 수집을 거부할 수 있습니다.</p>
<h2>5. 쿠키 거부 방법</h2><p>이용자는 브라우저 설정에서 쿠키 저장을 거부하거나 삭제할 수 있습니다. 쿠키를 거부해도 계산기는 그대로 이용할 수 있습니다.</p>
<h2>6. 문의</h2><p>개인정보 관련 문의는 %s로 연락해 주세요.</p>
<h2>7. 변경</h2><p>이 방침이 바뀌면 이 페이지에 알립니다. 최종 수정일: %s</p>""" % (cfg["updated"], contact, cfg["updated"])


def _terms(cfg):
    return """<h2>1. 목적</h2><p>이 약관은 셈터(이하 ‘사이트’)가 제공하는 계산기 서비스의 이용 조건을 정합니다.</p>
<h2>2. 서비스 내용</h2><p>사이트는 금융·생활 계산 도구와 관련 설명을 무료로 제공합니다. 서비스 내용은 사전 공지 없이 바뀌거나 중단될 수 있습니다.</p>
<h2>3. 책임의 한계</h2><p>계산 결과와 설명은 일반적인 기준에 따른 참고 정보이며, 법률·세무·금융 자문이 아닙니다. 실제 거래나 의사결정은 금융회사, 회사, 관계 기관의 공식 안내를 확인한 뒤 이용자 스스로 판단해야 하며, 사이트는 계산 결과를 이용해 생긴 손해에 책임지지 않습니다.</p>
<h2>4. 저작권</h2><p>사이트의 글과 디자인의 저작권은 사이트 운영자에게 있습니다. 출처를 밝히면 개인적·비상업적 목적으로 인용할 수 있습니다.</p>
<h2>5. 광고</h2><p>사이트에는 제3자 광고가 표시될 수 있으며, 광고 내용과 광고주와의 거래는 해당 광고주의 책임입니다.</p>
<p>시행일: %s</p>""" % cfg["updated"]


def _contact(cfg):
    email = cfg.get("contact_email") or ""
    if email:
        line = '<p>이메일: <a href="mailto:%s">%s</a></p>' % (email, email)
    else:
        line = '<p>이메일 주소는 곧 안내됩니다.</p>'
    return """<p>계산 오류 제보, 추가했으면 하는 계산기, 기타 문의는 아래로 보내 주세요. 확인 후 빠르게 반영하겠습니다.</p>%s
<p>보내실 때 어떤 계산기에서 어떤 값을 넣었는지 함께 적어 주시면 확인이 빨라요.</p>""" % line


STATIC_PAGES = [
{"slug": "about", "h1": "셈터 소개", "desc": "셈터는 설치 없이 바로 쓰는 무료 금융·생활 계산기 모음입니다.", "content": _about},
{"slug": "privacy", "h1": "개인정보처리방침", "desc": "셈터 개인정보처리방침", "content": _privacy},
{"slug": "terms", "h1": "이용약관", "desc": "셈터 이용약관", "content": _terms},
{"slug": "contact", "h1": "문의", "desc": "셈터 문의하기", "content": _contact},
]
