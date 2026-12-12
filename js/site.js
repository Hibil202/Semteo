// 셈터 공통: 계산기 찾기, 최근 쓴 계산기, 공유하기
(function () {
  var KEY = "semteo-recent";
  function read() {
    try { return JSON.parse(localStorage.getItem(KEY) || "[]"); } catch (e) { return []; }
  }

  // 계산기 페이지: 최근 쓴 목록에 기록
  var h1 = document.querySelector("h1[data-recent]");
  if (h1) {
    var slug = h1.getAttribute("data-recent");
    var list = read().filter(function (s) { return s !== slug; });
    list.unshift(slug);
    try { localStorage.setItem(KEY, JSON.stringify(list.slice(0, 4))); } catch (e) {}
  }

  // 첫 화면: 최근 쓴 계산기 보여 주기
  var recent = document.getElementById("recent");
  if (recent) {
    var ul = recent.querySelector("ul");
    read().forEach(function (s) {
      var a = document.querySelector('.grp:not(#recent) a[href="' + s + '/"]');
      if (a) ul.appendChild(a.parentNode.cloneNode(true));
    });
    if (ul.children.length) recent.hidden = false;
  }

  // 첫 화면: 계산기 찾기
  var q = document.getElementById("q");
  if (q) {
    var noq = document.getElementById("noq");
    q.addEventListener("input", function () {
      var v = q.value.replace(/\s+/g, "").toLowerCase();
      var shown = 0;
      document.querySelectorAll(".grp:not(#recent)").forEach(function (g) {
        var any = 0;
        g.querySelectorAll("li[data-k]").forEach(function (li) {
          var ok = !v || li.getAttribute("data-k").replace(/\s+/g, "").toLowerCase().indexOf(v) >= 0;
          li.hidden = !ok;
          if (ok) any++;
        });
        g.hidden = !any;
        shown += any;
      });
      if (recent && v) recent.hidden = true;
      if (noq) noq.hidden = shown > 0;
    });
  }

  // 계산기 페이지: 공유하기
  document.querySelectorAll("[data-share]").forEach(function (b) {
    b.addEventListener("click", function () {
      var msg = b.parentNode.querySelector(".share-msg");
      var data = { title: document.title, url: location.href.split("#")[0] };
      if (navigator.share) {
        navigator.share(data).catch(function () {});
        return;
      }
      var done = function () { if (msg) msg.textContent = "주소를 복사했어요. 카톡이나 문자에 붙여 넣으세요."; };
      if (navigator.clipboard) navigator.clipboard.writeText(data.url).then(done, function () { if (msg) msg.textContent = data.url; });
      else if (msg) msg.textContent = data.url;
    });
  });
})();
