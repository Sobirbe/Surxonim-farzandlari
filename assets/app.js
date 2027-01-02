// Films load from YouTube only after a visitor asks for one; without JavaScript the link opens YouTube.
document.addEventListener('click', function (event) {
  var link = event.target.closest && event.target.closest('a[data-video]');
  if (!link || event.ctrlKey || event.metaKey || event.shiftKey) return;
  event.preventDefault();
  var frame = document.createElement('iframe');
  frame.src = 'https://www.youtube-nocookie.com/embed/' + link.dataset.video + '?autoplay=1&rel=0';
  frame.title = link.dataset.title;
  frame.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen';
  frame.referrerPolicy = 'strict-origin-when-cross-origin';
  frame.allowFullscreen = true;
  link.replaceWith(frame);
  frame.focus();
});
// Directory / historical filtering with shareable URLs and cross-script search.
(function () {
  function norm(s) {
    s = (s || "").toLowerCase();
    var repl = {"ş":"sh","ç":"ch","ğ":"g","ö":"o","ü":"u","ʻ":"'","ʼ":"'","‘":"'","’":"'","`":"'",
      "қ":"q","ғ":"g","ҳ":"h","ў":"o","ж":"j","ш":"sh","ч":"ch","х":"x","я":"ya","ю":"yu","ё":"yo","а":"a","б":"b","в":"v","г":"g","д":"d","е":"e","з":"z","и":"i","й":"y","к":"k","л":"l","м":"m","н":"n","о":"o","п":"p","р":"r","с":"s","т":"t","у":"u","ф":"f","ц":"ts","щ":"sh","ъ":"","ы":"i","ь":"","э":"e","'":""};
    Object.keys(repl).forEach(function (k) { s = s.split(k).join(repl[k]); });
    s=s.normalize("NFKD").replace(/[\u0300-\u036f]/g,""); s=s.replace(/[^a-z0-9 ]/g, " ");
    [["termez","termiz"],["baysun","boysun"],["denau","denov"],["sherabad","sherobod"],
     ["jarkurgan","jarqorgon"],["jarqurgan","jarqorgon"],["shurchi","shorchi"],
     ["teshik tash","teshiktosh"],["teshiktash","teshiktosh"],["djarkurgan","jarqorgon"],["kara tepe","qoratepa"],["fayaz tepe","fayoztepa"],["fayaztepa","fayoztepa"],["surkhandarya","surxondaryo"],["surkhan","surxon"]]
     .forEach(function(pair){ s=s.replace(new RegExp("\\b"+pair[0]+"\\b","g"), pair[1]); });
    s=s.replace(/dj/g,"j").replace(/aev\b/g,"ayev"); return s.replace(/\s+/g," ").trim();
  }
  const legends = document.querySelector('.legends');
  if (legends) {
    const questions = [...legends.querySelectorAll('details')];
    function share(hash) {
      document.querySelectorAll('.langs a').forEach(link => { link.hash = hash; });
    }
    function revealQuestion() {
      const target = document.getElementById(location.hash.slice(1));
      if (questions.includes(target)) target.open = true;
      share(target ? location.hash : '');
    }
    questions.forEach(item => item.addEventListener('toggle', () => {
      const hash = '#' + item.id;
      if (!item.open && location.hash !== hash) return;
      const next = item.open ? hash : '';
      history.replaceState(null, '', location.pathname + location.search + next);
      share(next);
    }));
    window.addEventListener('hashchange', revealQuestion);
    revealQuestion();
    return;
  }
  const album = document.querySelector('.ph-history');
  if (album) {
    const pair = album.querySelector('.ph-views');
    if (pair) {
      const slider = album.querySelector('input[type="range"]');
      function reveal() {
        pair.style.setProperty('--cut', slider.value + '%');
      }
      slider.addEventListener('input', reveal);
      reveal();
      pair.classList.add('ready');
      slider.parentElement.hidden = false;
    }
    return;
  }
  const travel = document.querySelector('.chronicle.travel');
  if (travel) {
    function shareStory() {
      const story = document.getElementById(location.hash.slice(1));
      const hash = story && travel.contains(story) ? location.hash : '';
      document.querySelectorAll('.langs a').forEach(a => { a.hash = hash; });
      travel.querySelectorAll('aside a').forEach(link => {
        if (link.getAttribute('href') === hash) link.setAttribute('aria-current', 'location');
        else link.removeAttribute('aria-current');
      });
    }
    window.addEventListener('hashchange', shareStory);
    shareStory();
    return;
  }
  const dictionary = document.querySelector('.names .name-tools');
  if (dictionary) {
    const search = dictionary.querySelector('input');
    const kind = dictionary.querySelector('select');
    const output = dictionary.querySelector('output');
    const empty = document.querySelector('.name-empty');
    const fold = s => norm(s.replace(/[ʻʼ]/g, "'")).replace(/[' ]/g, '');
    const entries = [...document.querySelectorAll('article[data-names]')].map(el => ({
      el, names: el.dataset.names.split('|').map(fold),
      jump: document.querySelector('.name-layout nav a[href="#' + el.id + '"]')
    }));
    function applyNames(clearFragment) {
      const term = fold(search.value);
      let count = 0;
      for (const {el, names, jump} of entries) {
        const match = (!kind.value || kind.value === el.dataset.kind) &&
          (!term || names.some(name => name.includes(term)));
        el.hidden = jump.hidden = !match;
        if (match) count++;
      }
      output.textContent = count + ' / ' + entries.length;
      empty.hidden = count !== 0;
      if (clearFragment && location.hash) history.replaceState(null, '', location.pathname + location.search);
      document.querySelectorAll('.langs a').forEach(a => { a.hash = location.hash; });
    }
    function resetNames(clearFragment) {
      search.value = kind.value = '';
      applyNames(clearFragment);
    }
    function followEntry() {
      const entry = document.getElementById(location.hash.slice(1));
      if (entry && entry.matches('article[data-names]') && entry.hidden) {
        resetNames(false);
        entry.scrollIntoView();
      } else applyNames(false);
    }
    search.addEventListener('input', () => applyNames(true));
    kind.addEventListener('change', () => applyNames(true));
    dictionary.querySelector('button').addEventListener('click', () => {
      resetNames(true);
      search.focus();
    });
    window.addEventListener('hashchange', followEntry);
    window.addEventListener('pageshow', followEntry);
    if (window.matchMedia('(max-width:760px), (max-height:570px)').matches) {
      document.querySelector('.name-layout aside details').open = false;
    }
    dictionary.hidden = false;
    followEntry();
    return;
  }
  var list = document.getElementById("directory-list");
  if (list) {
    var q = document.getElementById("q"),
        ft = document.getElementById("f-territory"),
        fo = document.getElementById("f-occupation"),
        clear = document.getElementById("f-clear"),
        count = document.getElementById("result-count"),
        none = document.getElementById("no-results"),
        items = Array.prototype.slice.call(list.children), limit = 24;
    var moreBtn = document.createElement("button");
    moreBtn.type = "button"; moreBtn.className = "sc-more-btn";
    moreBtn.textContent = {"uz-cyrl":"Яна кўрсатиш","ru":"Показать ещё","en":"Show more"}[(location.pathname.match(/\/(uz-cyrl|ru|en)\//)||[])[1]] || "Yana körsatiş";
    list.after(moreBtn);
    moreBtn.addEventListener("click", function(){ limit += 24; apply(false); });
    function apply(push) {
      if (push) limit = 24;
      var query = norm(q ? q.value : ""), shown = 0, matched = 0;
      items.forEach(function (li) {
        var hay = norm(li.dataset.search);
        var ok = (!query || query.split(" ").every(function (w) { return hay.indexOf(w) !== -1; })) &&
                 (!ft || !ft.value || li.dataset.territory === ft.value) &&
                 (!fo || !fo.value || li.dataset.occupation === fo.value);
        if (ok) matched++;
        li.hidden = !ok || matched > limit; if (!li.hidden) shown++;
      });
      moreBtn.hidden = matched <= limit;
      if (count) {
        var isPlace = function (li) { return !!li.querySelector('a[href*="/hudud/"], a[href*="/yodgorliklar/"]'); };
        var peopleTotal = items.filter(function (li) { return !isPlace(li); }).length;
        var placesTotal = items.length - peopleTotal;
        var peopleFound = 0, placesFound = 0;
        items.forEach(function (li) {
          var hay = norm(li.dataset.search);
          var ok = (!query || query.split(" ").every(function (w) { return hay.indexOf(w) !== -1; })) &&
                   (!ft || !ft.value || li.dataset.territory === ft.value) &&
                   (!fo || !fo.value || li.dataset.occupation === fo.value);
          if (ok) { if (isPlace(li)) placesFound++; else peopleFound++; }
        });
        var lang = (location.pathname.match(/\/(uz-cyrl|ru|en)\//) || [])[1];
        var word = {"uz-cyrl": ["шахс", "жой"], ru: ["личности", "места"], en: ["people", "places"]}[lang] || ["şaxs", "joy"];
        var shownWord = {"uz-cyrl":"кўрсатилмоқда", ru:"показано", en:"showing"}[lang] || "körsatilmoqda";
        count.textContent = shownWord + ": " + shown + " · " + (placesTotal
          ? word[0] + ": " + peopleFound + " / " + peopleTotal + " · " + word[1] + ": " + placesFound + " / " + placesTotal
          : word[0] + ": " + peopleFound + " / " + peopleTotal);
      }
      if (none) none.hidden = matched !== 0;
      if (push) {
        var p = new URLSearchParams();
        if (q && q.value) p.set("q", q.value);
        if (ft && ft.value) p.set("hudud", ft.value);
        if (fo && fo.value) p.set("soha", fo.value);
        history.replaceState(null, "", p.toString() ? "?" + p.toString() : location.pathname);
      }
    }
    var params = new URLSearchParams(location.search);
    if (q && params.get("q")) q.value = params.get("q");
    if (ft && params.get("hudud")) ft.value = params.get("hudud");
    if (fo && params.get("soha")) fo.value = params.get("soha");
    [q, ft, fo].forEach(function (el) {
      if (el) el.addEventListener("input", function () { apply(true); });
    });
    if (clear) clear.addEventListener("click", function () {
      if (q) q.value = ""; if (ft) ft.value = ""; if (fo) fo.value = ""; apply(true);
    });
    apply(false);
  }
  var form = document.getElementById("nominate-form");
  if (form) {
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var d = new FormData(form), lines = [document.querySelector("main h1").textContent, ""];
      d.forEach(function (v, k) { lines.push(form.elements.namedItem(k).labels[0].firstChild.textContent + ": " + String(v).replace(/[<>&]/g, "")); });
      var blob = new Blob([lines.join("\n")], {type: "text/plain;charset=utf-8"});
      var a = document.createElement("a");
      a.href = URL.createObjectURL(blob); a.download = "nomzod.txt"; a.click();
      URL.revokeObjectURL(a.href);
    });
  }
})();
// Keep explicit deep links and user selections in sync without scrolling default visits.
(function () {
  const panel = document.getElementById("district-panel");
  const data = window.DISTRICT_DATA;
  if (!panel || !data) return;
  const toggle = document.getElementById("toggle-mahalla");
  if (toggle) toggle.addEventListener("change", () => document.body.classList.toggle("show-mahalla", toggle.checked));
  const controls = document.querySelectorAll(".dist-btn, .bw-district");
  const mobile = matchMedia("(max-width:900px)");
  function element(tag, text, cls) {
    const el = document.createElement(tag);
    if (text != null) el.textContent = text;
    if (cls) el.className = cls;
    return el;
  }
  function show(id, scroll) {
    if (!Object.prototype.hasOwnProperty.call(data, id)) return false;
    const d = data[id];
    controls.forEach(el => {
      const active = el.dataset.district === id;
      el.classList.toggle("sel", active);
      if (el.matches("button")) el.setAttribute("aria-pressed", String(active));
    });
    panel.replaceChildren(element("h2", d.name), element("p", d.total + ": " + d.count, "lede"));
    const fields = element("ul", null, "terr-list");
    d.occ.forEach(([field, count]) => {
      const item = element("li", field + " ");
      item.append(element("span", count, "count"));
      fields.append(item);
    });
    panel.append(fields);
    if (d.count > d.people.length)
      panel.append(element("p", d.preview + " " + d.people.length + " / " + d.count, "small"));
    const people = element("ul", null, "terr-list");
    d.people.forEach(person => {
      const item = element("li");
      const link = element("a", person.name);
      link.href = person.url;
      item.append(link, " ", element("span", person.meta, "small"));
      people.append(item);
    });
    const more = element("a", window.VIEW_ALL + " →");
    more.href = d.url;
    panel.append(people, more);
    if (scroll) requestAnimationFrame(() => panel.scrollIntoView({block:"start", behavior:"instant"}));
    return true;
  }
  controls.forEach(el => {
    const target = el.closest("a") || el;
    target.addEventListener("click", event => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      const id = el.dataset.district;
      if (show(id, mobile.matches)) history.replaceState(null, "", "#" + id);
    });
  });
  const fallback = Object.keys(data).sort((a,b) => data[b].count - data[a].count)[0];
  function fromHash() {
    if (!show(location.hash.slice(1), mobile.matches)) show(fallback, false);
  }
  window.addEventListener("hashchange", fromHash);
  fromHash();
})();
// Sightseeing discovery filters
(function(){
 var grid=document.getElementById("sight-grid"); if(!grid) return;
 var q=document.getElementById("sight-q"), dist=document.getElementById("sight-dist"), cat="";
 function norm(s){s=(s||"").toLowerCase();var repl={"ş":"sh","ç":"ch","ğ":"g","ö":"o","ü":"u","ʻ":"","ʼ":"","‘":"","’":"","`":"","қ":"q","ғ":"g","ҳ":"h","ў":"o","ж":"j","ш":"sh","ч":"ch","х":"x","я":"ya","ю":"yu","ё":"yo","а":"a","б":"b","в":"v","г":"g","д":"d","е":"e","з":"z","и":"i","й":"y","к":"k","л":"l","м":"m","н":"n","о":"o","п":"p","р":"r","с":"s","т":"t","у":"u","ф":"f","ц":"ts","щ":"sh","ъ":"","ы":"i","ь":"","э":"e","'":""};
  Object.keys(repl).forEach(function(k){s=s.split(k).join(repl[k]);});
  s=s.normalize("NFKD").replace(/[\u0300-\u036f]/g,"").replace(/[^a-z0-9 ]/g," ");
  [["termez","termiz"],["baysun","boysun"],["denau","denov"],["sherabad","sherobod"],["jarkurgan","jarqorgon"],["shurchi","shorchi"],["shurci","shorchi"],["teshik tash","teshiktosh"],["teshiktash","teshiktosh"],["djarkurgan","jarqorgon"],["kara tepe","qoratepa"],["fayaz tepe","fayoztepa"],["fayaztepa","fayoztepa"],["surkhandarya","surxondaryo"],["surkhan","surxon"]]
  .forEach(function(pair){s=s.replace(new RegExp("\\b"+pair[0]+"\\b","g"),pair[1]);});
  return s.replace(/\s+/g," ").trim();}
 function apply(){
  var needle=norm(q?q.value:""), shown=0;
  grid.querySelectorAll(".story-card").forEach(function(card){
   var ok=(!cat||card.dataset.cat===cat)&&(!dist||!dist.value||card.dataset.district===dist.value)
     &&(!needle||needle.split(" ").every(function(w){return (norm(card.dataset.search)+" "+norm(card.textContent)).indexOf(w)>-1;}));
   card.style.display=ok?"":"none"; if(ok)shown++;
  });
  document.getElementById("sight-none").hidden=shown>0;
 }
 if(q)q.addEventListener("input",apply); if(dist)dist.addEventListener("change",apply);
 document.querySelectorAll(".cat-tile").forEach(function(b){b.addEventListener("click",function(){
  cat=(cat===b.dataset.cat)?"":b.dataset.cat; var det=grid.closest("details"); if(det)det.open=true;
  document.querySelectorAll(".cat-tile").forEach(function(x){x.classList.toggle("sel",x.dataset.cat===cat);});
  apply(); grid.scrollIntoView({behavior:"smooth"});
 });});
 var rnd=document.getElementById("sight-random");
 if(rnd) rnd.addEventListener("click",function(){
  var cards=[].slice.call(grid.querySelectorAll(".story-card"));
  var pick=cards[Math.floor(Math.random()*cards.length)];
  var link=pick.querySelector("a"); if(link) location.href=link.href;
 });
})();
// Rotating hero photo per visit
(function(){
 var img=document.querySelector(".hero img"), credit=document.querySelector(".hero-credit");
 if(!img||!window.HERO_POOL||!window.HERO_POOL.length) return;
 var pick=window.HERO_POOL[Math.floor(Math.random()*window.HERO_POOL.length)];
 var pre=new Image();
 pre.onload=function(){ img.src=pick.url; img.alt=pick.name;
   if(credit) credit.textContent=pick.name+" · "+pick.author+", "+pick.license; };
 pre.src=pick.url;
})();

// Stories by type, and people by field on district pages.
(function () {
  function choose(buttons, attribute, items, matches) {
    buttons.forEach(button => button.addEventListener("click", () => {
      buttons.forEach(b => b.setAttribute("aria-pressed", String(b === button)));
      items.forEach(item => { item.hidden = !matches(item, button.dataset[attribute]); });
    }));
  }
  choose(document.querySelectorAll("[data-storycat]"), "storycat", document.querySelectorAll("#stories .story-card"),
    (card, kind) => kind === "all" || card.dataset.cat === kind);
  choose(document.querySelectorAll("[data-field]"), "field", document.querySelectorAll(".sc-list .person"),
    (person, field) => !field || person.dataset.occupation === field);
})();
var rs=document.getElementById('random-story');if(rs)rs.onclick=()=>{var l=[...document.querySelectorAll('.story-card a')];location.href=l[Math.floor(Math.random()*l.length)].href};

window.zoomMap=function(btn,f){var svg=btn.parentElement.nextElementSibling,g=svg.querySelector('.map-g');var z=parseFloat(g.dataset.z||1)*f;z=Math.max(.6,Math.min(4,z));g.dataset.z=z;g.setAttribute('transform','translate('+(400-400*z)+' '+(310-310*z)+') scale('+z+')');};
// Without JavaScript the navigation stays visible and native disclosures still work.
(function () {
  const header = document.querySelector(".top");
  const toggle = header && header.querySelector(".nav-toggle");
  if (!toggle) return;
  const groups = header.querySelectorAll("details.nav-group");
  const mobile = matchMedia("(max-width:1080px)");
  function closeGroups(except) {
    groups.forEach(group => { if (group !== except) group.open = false; });
  }
  function closeMenu() {
    closeGroups();
    toggle.setAttribute("aria-expanded", "false");
  }
  toggle.hidden = false;
  toggle.addEventListener("click", () => {
    if (toggle.getAttribute("aria-expanded") === "true") closeMenu();
    else toggle.setAttribute("aria-expanded", "true");
  });
  groups.forEach(group => group.addEventListener("toggle", () => {
    if (group.open) closeGroups(group);
  }));
  document.addEventListener("click", event => {
    if (!header.contains(event.target)) closeMenu();
  });
  header.addEventListener("keydown", event => {
    if (event.key !== "Escape") return;
    const active = header.querySelector("details[open]");
    if (active) {
      active.open = false;
      active.querySelector("summary").focus();
    } else if (mobile.matches) {
      closeMenu();
      toggle.focus();
    }
  });
  mobile.addEventListener("change", closeMenu);
  window.addEventListener("pageshow", closeMenu);
})();

// District pages: frame the small map around the whole outline so nothing is cut off.
(function () {
  if (!/\/hudud\/[a-z-]+\/(?:index\.html)?$/.test(location.pathname)) return;
  var svg = document.querySelector("main .place-grid svg");
  if (!svg || !svg.getBBox) return;
  var box = svg.getBBox();
  if (!box.width || !box.height) return;
  var pad = Math.max(box.width, box.height) * 0.06;
  svg.setAttribute("viewBox", [box.x - pad, box.y - pad, box.width + 2 * pad, box.height + 2 * pad].join(" "));
  svg.removeAttribute("height");
  svg.style.height = "auto";
  svg.style.maxHeight = "320px";
})();

// Language switch preserves query + fragment (filters, tabs, anchors).
(function () {
  document.querySelectorAll('.langs a').forEach(function (a) {
    a.addEventListener('click', function () {
      if (location.search) a.search = location.search;
      if (location.hash) a.hash = location.hash;
    });
  });
  // Era disclosures open from jump links / deep links.
  function openEra() {
    var el = location.hash && document.querySelector('details.sc-era' + location.hash);
    if (el) { el.open = true; el.scrollIntoView(); }
    var det = location.hash && document.getElementById(location.hash.slice(1));
    if (det && det.tagName === 'DETAILS') det.open = true;
  }
  window.addEventListener('hashchange', openEra); openEra();
  // Story filter reveals collapsed cards.
  document.querySelectorAll('[data-storycat]').forEach(function (b) {
    b.addEventListener('click', function () {
      document.querySelectorAll('details.sc-more-cards').forEach(function (d) { d.open = true; });
    });
  });
  // Heritage landing filters.
  var grid = document.getElementById('heritage-grid');
  if (grid) {
    var cat = document.getElementById('heritage-cat'), dist = document.getElementById('heritage-dist'),
        q = document.getElementById('heritage-q'), out = document.getElementById('heritage-count');
    var cards = Array.prototype.slice.call(grid.querySelectorAll('.story-card'));
    function applyH() {
      var needle = (q && q.value || '').toLowerCase(), shown = 0;
      cards.forEach(function (c) {
        var ok = (!cat || !cat.value || c.dataset.cat === cat.value) &&
                 (!dist || !dist.value || c.dataset.district === dist.value) &&
                 (!needle || (c.dataset.search + ' ' + c.textContent.toLowerCase()).indexOf(needle) > -1);
        c.hidden = !ok; if (ok) shown++;
      });
      if (out) out.textContent = shown + ' / ' + cards.length;
      var det = grid.closest('details'); if (det && (cat.value || dist.value || needle)) det.open = true;
    }
    [cat, dist, q].forEach(function (el) { if (el) el.addEventListener('input', applyH); });
    applyH();
  }
})();
