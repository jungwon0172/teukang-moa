/* 특강모아: 검색, 조건 고르기, 찜, 비교함, 일정, 추천, 계산기, 노트 */
(function () {
  'use strict';
  var TM = window.TM || { places: {}, index: [] }, D = document, H = D.documentElement;
  var $ = function (s, r) { return (r || D).querySelector(s); }, $$ = function (s, r) { return [].slice.call((r || D).querySelectorAll(s)); };
  var mem = {};
  var store = {
    raw: function (k) { try { return localStorage.getItem(k); } catch (x) { return k in mem ? mem[k] : null; } },
    put: function (k, v) { mem[k] = v; try { localStorage.setItem(k, v); } catch (x) {} },
    get: function (k, d) { try { var v = JSON.parse(store.raw('teukgangmoa.' + k)); return v == null ? d : v; } catch (x) { return d; } },
    set: function (k, v) { store.put('teukgangmoa.' + k, JSON.stringify(v)); }
  };
  var esc = function (s) { return String(s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); };
  var won = function (n) { return Math.round(n).toLocaleString('ko-KR') + '원'; };
  var today = new Date(Date.now() + 9 * 36e5).toISOString().slice(0, 10); // 한국 날짜

  /* 화면 설정 */
  var tb = $('[data-theme-btn]'), bb = $('[data-big]');
  function look() { tb.setAttribute('aria-pressed', H.getAttribute('data-theme') === 'dark'); bb.setAttribute('aria-pressed', H.classList.contains('big')); }
  tb.onclick = function () { var t = H.getAttribute('data-theme') === 'dark' ? 'light' : 'dark'; H.setAttribute('data-theme', t); store.put('teukgangmoa.theme', t); look(); };
  bb.onclick = function () { store.put('teukgangmoa.big', H.classList.toggle('big') ? '1' : '0'); look(); };
  look();
  D.addEventListener('click', function (e) { var m = $('details.menu'); if (m.open && !m.contains(e.target)) m.open = false; });
  D.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') $('details.menu').open = false;
    if (e.key === '/' && !/INPUT|TEXTAREA|SELECT/.test(D.activeElement.tagName)) { e.preventDefault(); openSearch(''); }
  });

  /* 쿠키 선택: 거부하거나 고르지 않으면 맞춤이 아닌 광고만 요청 */
  var CK = 'teukgangmoa_cookie_consent', ban = $('#cookie-banner');
  function consent(v) { store.put(CK, v); (window.adsbygoogle = window.adsbygoogle || []).requestNonPersonalizedAds = v === 'accepted' ? 0 : 1; ban.classList.remove('show'); }
  if (!store.raw(CK)) ban.classList.add('show');
  $('#cookie-accept').onclick = function () { consent('accepted'); };
  $('#cookie-decline').onclick = function () { consent('declined'); };
  $$('[data-consent-open]').forEach(function (b) { b.onclick = function () { ban.classList.add('show'); $('#cookie-decline').focus(); }; });

  /* 검색 */
  var dlg = $('#search'), q = $('#q'), out = $('#q-out');
  function openSearch(v) { if (!dlg.open) dlg.showModal(); q.value = v; search(); q.focus(); }
  function search() {
    var t = q.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
    if (!t.length) { out.innerHTML = '<p class="hint">예: 부산, 요리, 무료, 재테크, 서울도서관</p>'; return; }
    var r = TM.index.map(function (x) {
      var a = x.t.toLowerCase(), b = (x.s + ' ' + x.w).toLowerCase(), s = 0;
      for (var i = 0; i < t.length; i++) { if (a.indexOf(t[i]) >= 0) s += 5; else if (b.indexOf(t[i]) >= 0) s += 2; else return null; }
      return { x: x, s: s + (x.k === '신청처' ? 1 : 0) };
    }).filter(Boolean).sort(function (a, b) { return b.s - a.s; }).slice(0, 20);
    out.innerHTML = r.length ? '<p class="hint">' + r.length + '개를 찾았습니다.</p>' + r.map(function (o) { return '<a href="' + o.x.u + '"><small>' + o.x.k + '</small><b>' + esc(o.x.t) + '</b><span>' + esc(o.x.s) + '</span></a>'; }).join('') : '<p class="hint">찾은 것이 없습니다. 낱말을 줄이거나 <a href="/regions.html">지역별 안내</a>를 보세요.</p>';
  }
  q.oninput = search;
  q.onkeydown = function (e) { if (e.key === 'Escape') { e.preventDefault(); dlg.close(); } if (e.key === 'Enter') { e.preventDefault(); var a = $('a[href]', out); if (a) location.href = a.href; } };
  dlg.onclick = function (e) { if (e.target === dlg) dlg.close(); };
  $$('[data-search-open]').forEach(function (b) { b.onclick = function () { openSearch(''); }; });
  $$('[data-q]').forEach(function (b) { b.onclick = function () { openSearch(b.getAttribute('data-q')); }; });

  /* 찜과 비교함 */
  var ok = function (a) { return a.filter(function (i) { return TM.places[i]; }); };
  var saved = ok(store.get('saved', [])), cmp = ok(store.get('compare', [])).slice(0, 3);
  function paint() {
    $$('[data-save]').forEach(function (b) { var on = saved.indexOf(b.getAttribute('data-save')) >= 0; b.setAttribute('aria-pressed', on); $('span', b).textContent = on ? '찜함' : '찜'; });
    $$('[data-cmp]').forEach(function (b) { var on = cmp.indexOf(b.getAttribute('data-cmp')) >= 0; b.setAttribute('aria-pressed', on); $('span', b).textContent = on ? '비교에 담김' : '비교 담기'; });
    var bar = $('#cmp-bar'), show = cmp.length && !$('#cmp-out'); bar.hidden = !show;
    if (show) $('span', bar).textContent = '비교함 ' + cmp.length + '곳';
  }
  function toast(t) { var s = $('#cmp-bar'); s.hidden = false; $('span', s).textContent = t; clearTimeout(toast.t); toast.t = setTimeout(paint, 2600); }
  D.addEventListener('click', function (e) {
    var b = e.target.closest('[data-save],[data-cmp]'); if (!b) return;
    var s = b.hasAttribute('data-save'), id = b.getAttribute(s ? 'data-save' : 'data-cmp'), a = s ? saved : cmp, i = a.indexOf(id);
    if (i >= 0) a.splice(i, 1); else if (!s && a.length >= 3) { toast('세 곳까지 담을 수 있습니다'); return; } else a.push(id);
    store.set(s ? 'saved' : 'compare', a); paint(); if (s && $('#saved')) drawSaved(); if (!s && $('#cmp-out')) drawCmp();
  });
  $('[data-cmp-clear]').onclick = function () { cmp = []; store.set('compare', cmp); paint(); };
  paint();

  /* 조건 고르기, 펼치기 */
  var F = $('#filters');
  if (F) {
    var run = function () {
      var f = {}, any = false, n = 0; $$('select', F).forEach(function (s) { f[s.getAttribute('data-f')] = s.value; if (s.value) any = true; });
      var root = $('#places') || D;
      $$('[data-card]', root).forEach(function (c) {
        var hit = (!f.fee || c.getAttribute('data-fee') === f.fee) && ['reg', 'day', 'who'].every(function (k) { return !f[k] || (' ' + c.getAttribute('data-' + k) + ' ').indexOf(' ' + f[k] + ' ') >= 0; });
        if (any && c.classList.contains('ended')) hit = false;
        c.hidden = !hit; if (hit && !c.classList.contains('ended')) n++;
      });
      $$('.cat-sec').forEach(function (s) { s.hidden = !$('[data-card]:not([hidden])', s); });
      H.classList.toggle('filtering', any);
      $('#f-count').textContent = any ? n + '곳이 맞습니다.' : ''; $('#f-empty').hidden = n > 0;
    };
    F.onchange = run; F.onreset = function () { setTimeout(run); };
  }
  $$('[data-expand]').forEach(function (b) { b.onclick = function () { var g = b.previousElementSibling; g.classList.remove('fold'); b.remove(); var a = $$('h3 a', g)[3]; if (a) a.focus(); }; });

  /* 일정 상태 */
  function state(v) {
    if (v.e < today) return ['past', '지난 일정'];
    if (v.walk) return ['open', v.s === today ? '오늘 열림' : '신청 없이 참석'];
    if (v.rs && v.rs > today) return ['soon', '접수 예정'];
    if (v.re && v.re < today) return ['closed', '접수 마감'];
    if (v.s <= today) return ['closed', '진행 중'];
    return ['open', v.re && (Date.parse(v.re) - Date.parse(today)) / 864e5 <= 3 ? '마감 임박' : '접수 중'];
  }
  $$('.ev-list').forEach(function (l) {
    var lim = +l.getAttribute('data-ev-limit') || 99, n = 0;
    $$('.ev', l).map(function (c) {
      var v = {}; ['rs', 're', 's', 'e', 'walk'].forEach(function (k) { v[k] = c.getAttribute('data-' + k); });
      var g = c.classList.contains('guess'), s = g ? [v.e < today ? 'past' : 'plain', ''] : state(v);
      if (!g) { var b = $('.state', c); b.textContent = s[1]; b.className = 'state ' + s[0]; }
      return { c: c, s: s[0], o: { open: 0, soon: 1, closed: 2, plain: 3, past: 9 }[s[0]], d: (s[0] === 'soon' ? v.rs : v.re || v.s) };
    }).sort(function (a, b) { return a.o - b.o || (a.d < b.d ? -1 : 1); }).forEach(function (x) {
      l.appendChild(x.c); x.c.hidden = x.s === 'past' || n >= lim || (lim < 99 && x.s === 'closed'); if (!x.c.hidden) n++;
    });
    if (!n) { var h = l.previousElementSibling; if (l.id === 'ev-all') $('#ev-empty').hidden = false; else if (h && h.id === 'ev') h.hidden = true; }
  });

  /* 접수 달력 */
  var cal = $('#cal');
  if (cal) {
    var E = JSON.parse(cal.getAttribute('data-events')), Y = +today.slice(0, 4), M = +today.slice(5, 7) - 1, p2 = function (n) { return (n < 10 ? '0' : '') + n; };
    var cls = { '접수 시작': 'a', '접수 마감': 'b', '행사': 'c', '공지 확인': 'd' };
    var draw = function (pick) {
      var ym = Y + '-' + p2(M + 1), first = new Date(Date.UTC(Y, M, 1)).getUTCDay(), last = new Date(Date.UTC(Y, M + 1, 0)).getUTCDate();
      var h = ['일', '월', '화', '수', '목', '금', '토'].map(function (d) { return '<div class="dow">' + d + '</div>'; }).join('');
      for (var i = 0; i < first; i++) h += '<div class="day off"></div>';
      for (var d = 1; d <= last; d++) {
        var k = ym + '-' + p2(d), ev = E.filter(function (x) { return x[0] === k; });
        h += (ev.length ? '<button type="button" data-day="' + k + '" aria-label="' + (M + 1) + '월 ' + d + '일 일정 ' + ev.length + '개"' : '<div') + ' class="day' + (k === today ? ' today' : '') + (k === pick ? ' pick' : '') + '"><span>' + d + '</span>' + ev.map(function (x) { return '<i class="' + cls[x[1]] + '">' + x[1] + '</i>'; }).join('') + (ev.length ? '</button>' : '</div>');
      }
      for (var z = (first + last) % 7; z && z < 7; z++) h += '<div class="day off"></div>';
      $('#cal-title').textContent = Y + '년 ' + (M + 1) + '월'; $('#cal-grid').innerHTML = h;
      var L = E.filter(function (x) { return pick ? x[0] === pick : x[0].slice(0, 7) === ym; });
      $('#cal-list').innerHTML = L.length ? '<ul>' + L.map(function (x) { return '<li' + (x[0] < today ? ' class="gone"' : '') + '><b>' + (+x[0].slice(5, 7)) + '월 ' + (+x[0].slice(8)) + '일</b><i class="' + cls[x[1]] + '">' + x[1] + '</i><span>' + esc(x[2]) + '</span><a href="' + x[3] + '">달력에 넣기</a></li>'; }).join('') + '</ul>' : '<p class="hint">이 달에 확인한 일정이 없습니다.</p>';
    };
    cal.onclick = function (e) {
      var b = e.target.closest('[data-cal],[data-day]'); if (!b) return;
      if (b.hasAttribute('data-day')) return draw(b.getAttribute('data-day'));
      M += +b.getAttribute('data-cal'); if (M < 0) { M = 11; Y--; } if (M > 11) { M = 0; Y++; } draw();
    };
    draw();
  }

  /* 5문항 추천 */
  var quiz = $('#quiz');
  if (quiz) quiz.onsubmit = function (e) {
    e.preventDefault(); var a = {}; ['w', 'r', 'f', 'd', 'k'].forEach(function (k) { var i = $('input[name=' + k + ']:checked', quiz); if (i) a[k] = i.value; });
    if (Object.keys(a).length < 5) { $('#quiz-err').textContent = '다섯 가지를 모두 골라 주세요.'; return; } $('#quiz-err').textContent = '';
    var cheap = ['inabooks', 'hyundai-culture', 'somssidang'];
    var r = Object.keys(TM.places).map(function (id) {
      var p = TM.places[id], s = 0, y = [], n = [];
      if (p.r.indexOf(a.r) < 0) return null;
      y.push(TM.reg[a.r] + '에서 갈 수 있습니다');
      if (p.k === a.k) { s += 5; y.push('하고 싶은 일과 분야가 맞습니다'); }
      if (p.w.indexOf(a.w) >= 0) { s += 2.5; y.push(TM.who[a.w] + ' 가기에 어울립니다'); }
      if (p.d.indexOf(a.d) >= 0) { s += 2; y.push(TM.day[a.d] + ' 일정이 있습니다'); } else n.push(TM.day[a.d] + ' 일정은 직접 확인해야 합니다');
      if (a.f === 'free') { if (p.f === 'free') { s += 4; y.push('대부분 무료입니다'); } else if (p.f === 'mix') { s += 1; n.push('유료 행사도 섞여 있습니다'); } else { s -= 4; n.push('돈이 듭니다'); } }
      if (a.f === 'low') { if (p.f !== 'paid' || cheap.indexOf(id) >= 0) { s += 2; y.push('5만 원 아래에서 고를 수 있습니다'); } else if (p.k === 'business') { s -= 5; n.push('5만 원을 넘습니다'); } }
      return { id: id, p: p, s: s, y: y, n: n };
    }).filter(Boolean).sort(function (x, y) { return y.s - x.s; }).slice(0, 3);
    $('#quiz-out').innerHTML = '<h2 class="block-title" tabindex="-1">이렇게 골라 봤어요</h2>' + r.map(function (x, i) { return '<article class="rec"><b class="rk">' + (i + 1) + '</b><div><h3><a href="/platform/' + x.id + '.html">' + esc(x.p.n) + '</a></h3><p>' + esc(x.p.e) + '</p><ul>' + x.y.map(function (t) { return '<li>' + esc(t) + '</li>'; }).join('') + x.n.map(function (t) { return '<li class="no">' + esc(t) + '</li>'; }).join('') + '</ul><button type="button" class="mini" data-cmp="' + x.id + '"><span></span></button></div></article>'; }).join('');
    paint(); $('#quiz-out h2').focus(); $('#quiz-out').scrollIntoView({ block: 'start' });
  };

  /* 비교함 */
  function drawCmp() {
    $$('[data-pick]').forEach(function (s) { s.value = cmp[+s.getAttribute('data-pick')] || ''; });
    if (!cmp.length) { $('#cmp-out').innerHTML = '<p class="empty">위에서 두 곳을 골라 보세요.</p>'; return; }
    var P = cmp.map(function (i) { return TM.places[i]; });
    var rows = [['분야', 'c'], ['비용', 'fl'], ['지역', 'rl'], ['접수', 'y'], ['시간', function (p) { return p.d.map(function (d) { return TM.day[d]; }).join(', '); }], ['맞는 사람', 'fit'], ['안 맞는 사람', 'no'], ['금액 예시', 'p'], ['환불', 'rf'], ['위치', 'l']];
    $('#cmp-out').innerHTML = '<div class="table-wrap"><table class="data-table vs"><thead><tr><th scope="col">항목</th>' + P.map(function (p, i) { return '<th scope="col"><a href="/platform/' + cmp[i] + '.html">' + esc(p.n) + '</a></th>'; }).join('') + '</tr></thead><tbody>' + rows.map(function (r) { return '<tr><td data-l="항목">' + r[0] + '</td>' + P.map(function (p) { return '<td data-l="' + esc(p.n) + '">' + esc((typeof r[1] === 'function' ? r[1](p) : p[r[1]]) || '확인 필요') + '</td>'; }).join('') + '</tr>'; }).join('') + '</tbody></table></div>';
  }
  if ($('#cmp-out')) { $$('[data-pick]').forEach(function (s) { s.onchange = function () { cmp = $$('[data-pick]').map(function (x) { return x.value; }).filter(function (v, i, a) { return v && a.indexOf(v) === i; }); store.set('compare', cmp); drawCmp(); }; }); drawCmp(); }

  /* 계산기 */
  if ($('#calc-total')) {
    var N = function (i) { return Math.max(0, parseFloat($('#' + i).value) || 0); };
    var calc = function () {
      var n = Math.max(1, Math.floor(N('c-n'))), miss = Math.min(n, Math.floor(N('c-miss'))), go = n - miss, mat = N('c-mat') * go, bus = N('c-bus') * go, t = N('c-fee') + mat + N('c-tool') + bus;
      $('#c-out').innerHTML = '<b>' + won(t) + '</b><p>' + (go ? '실제로 ' + go + '번 간다면 한 번에 ' + won(t / go) + '입니다.' : '한 번도 가지 않으면 수강료와 도구값만 나갑니다.') + ' 수강료 ' + won(N('c-fee')) + ', 재료비 ' + won(mat) + ', 도구 ' + won(N('c-tool')) + ', 교통비 ' + won(bus) + '을 더했습니다.' + (miss ? ' 빠진 날의 재료비는 내지 않는 것으로 계산했으니 규정을 확인하세요.' : '') + '</p>';
      var fee = N('r-fee'), m = Math.max(1, Math.floor(N('r-m'))), w = Math.max(1, Math.floor(N('r-w'))), a = Math.min(m * w, Math.floor(N('r-a'))), one = fee / m, back, why;
      if (a === 0) { back = fee; why = '수업이 시작되기 전이라 전액입니다.'; } else {
        var mi = Math.floor((a - 1) / w), k = a - mi * w, rate = k * 3 <= w ? 2 / 3 : k * 2 <= w ? 0.5 : 0, rest = m - mi - 1;
        back = one * rate + one * rest; why = (mi + 1) + '번째 달 수업 ' + w + '번 가운데 ' + k + '번이 지나 그달은 ' + (rate === 0 ? '돌려받지 못하고' : (rate === 0.5 ? '2분의 1' : '3분의 2') + '인 ' + won(one * rate) + '을 받고') + ', 남은 ' + rest + '달의 ' + won(one * rest) + '은 전액 받습니다.';
      }
      $('#r-out').innerHTML = '<b>' + won(back) + '</b><p>' + why + '</p>';
    };
    $$('.calc input').forEach(function (i) { i.oninput = calc; }); calc();
  }

  /* 찜, 수강 노트 */
  function drawSaved() { $('#saved').innerHTML = saved.length ? saved.map(function (i) { var p = TM.places[i]; return '<div class="srow"><div><a href="/platform/' + i + '.html"><b>' + esc(p.n) + '</b></a><p>' + esc(p.fl + ' · ' + p.rl + ' · ' + p.y) + '</p></div><button type="button" class="mini" data-save="' + i + '" aria-pressed="true"><span>찜함</span></button></div>'; }).join('') : '<p class="empty">아직 찜한 곳이 없습니다. 카드의 찜 버튼을 눌러 보세요.</p>'; }
  if ($('#note')) {
    var notes = store.get('notes', []), nf = $('#note'), edit = null;
    var dn = function () { $('#notes').innerHTML = notes.length ? notes.map(function (n, i) { return '<article class="nrow"><h3>' + esc(n.t) + '</h3><small>' + esc(n.d || '날짜 없음') + '</small>' + [['기억', n.a], ['생각', n.b], ['할 일', n.c]].map(function (x) { return x[1] ? '<p><b>' + x[0] + '</b> ' + esc(x[1]).replace(/\n/g, '<br>') + '</p>' : ''; }).join('') + '<button type="button" class="mini" data-ed="' + i + '">고치기</button><button type="button" class="mini" data-del="' + i + '">지우기</button></article>'; }).join('') : '<p class="empty">첫 노트를 남겨 보세요.</p>'; };
    var fld = { t: '#n-t', d: '#n-d', a: '#n-a', b: '#n-b', c: '#n-c' }; $('#n-d').value = today;
    nf.onsubmit = function (e) { e.preventDefault(); var n = {}; for (var k in fld) n[k] = $(fld[k]).value.trim(); if (!n.t) return; if (edit != null) notes[edit] = n; else notes.unshift(n); edit = null; store.set('notes', notes); nf.reset(); $('#n-d').value = today; $('#n-msg').textContent = '저장했습니다.'; dn(); };
    $('#notes').onclick = function (e) { var b = e.target; if (b.hasAttribute('data-del')) { if (!b.dataset.sure) { b.dataset.sure = 1; b.textContent = '한 번 더 누르면 지워집니다'; return; } notes.splice(+b.getAttribute('data-del'), 1); edit = null; store.set('notes', notes); dn(); } if (b.hasAttribute('data-ed')) { edit = +b.getAttribute('data-ed'); for (var k in fld) $(fld[k]).value = notes[edit][k]; $('#n-t').focus(); } };
    $('#n-export').onclick = function () { if (!notes.length) { $('#n-msg').textContent = '내려받을 노트가 없습니다.'; return; } var t = notes.map(function (n) { return n.t + ' (' + n.d + ')\n기억나는 것: ' + n.a + '\n내 생각: ' + n.b + '\n해 볼 일: ' + n.c; }).join('\n\n'), a = D.createElement('a'); a.href = URL.createObjectURL(new Blob(['\ufeff' + t], { type: 'text/plain' })); a.download = 'teukang-note-' + today + '.txt'; D.body.appendChild(a); a.click(); a.remove(); };
    $('#n-clear').onclick = function () { if (!this.dataset.sure) { this.dataset.sure = 1; this.textContent = '찜과 노트를 정말 모두 지울까요? 한 번 더 누르세요'; return; } notes = []; saved = []; edit = null; store.set('notes', notes); store.set('saved', saved); delete this.dataset.sure; this.textContent = '모두 지우기'; dn(); drawSaved(); };
    dn(); drawSaved();
  }

  /* 체크리스트 */
  if ($('.chk')) {
    var ck = store.get('check', {}), G = $$('.chk'), show = function (t) { G.forEach(function (g, i) { g.hidden = !(i === 0 || i === G.length - 1 || i === t); }); $$('[data-tab]').forEach(function (b) { b.setAttribute('aria-pressed', +b.getAttribute('data-tab') === t); }); };
    $$('[data-chk]').forEach(function (i) { i.checked = !!ck[i.getAttribute('data-chk')]; i.onchange = function () { ck[i.getAttribute('data-chk')] = i.checked ? 1 : 0; store.set('check', ck); }; });
    $$('[data-tab]').forEach(function (b) { b.onclick = function () { ck.tab = +b.getAttribute('data-tab'); store.set('check', ck); show(ck.tab); }; });
    $('#chk-clear').onclick = function () { ck = { tab: ck.tab }; store.set('check', ck); $$('[data-chk]').forEach(function (i) { i.checked = false; }); }; show(ck.tab || 1);
  }

  /* 용어 찾기 */
  if ($('#g-q')) $('#g-q').oninput = function () { var t = this.value.trim(), n = 0; $$('#gloss > div').forEach(function (d) { d.hidden = t && d.textContent.indexOf(t) < 0; if (!d.hidden) n++; }); $('#g-empty').hidden = n > 0; };
})();
