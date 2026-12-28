// Directory / historical filtering with shareable URLs and cross-script search.
(function () {
  function norm(s) {
    s = (s || "").toLowerCase();
    var repl = {"ş":"sh","ç":"ch","ğ":"g","ö":"o","ü":"u","‘":"'","’":"'","`":"'",
      "қ":"q","ғ":"g","ҳ":"h","ў":"o","ж":"j","ш":"sh","ч":"ch","х":"x","я":"ya","ю":"yu","ё":"yo","а":"a","б":"b","в":"v","г":"g","д":"d","е":"e","з":"z","и":"i","й":"y","к":"k","л":"l","м":"m","н":"n","о":"o","п":"p","р":"r","с":"s","т":"t","у":"u","ф":"f","ц":"ts","щ":"sh","ъ":"","ы":"i","ь":"","э":"e","'":""};
    Object.keys(repl).forEach(function (k) { s = s.split(k).join(repl[k]); });
    s=s.normalize("NFKD").replace(/[\u0300-\u036f]/g,""); return s.replace(/[^a-z0-9' ]/g, " ").trim();
  }
  var list = document.getElementById("directory-list");
  if (list) {
    var q = document.getElementById("q"),
        ft = document.getElementById("f-territory"),
        fo = document.getElementById("f-occupation"),
        clear = document.getElementById("f-clear"),
        count = document.getElementById("result-count"),
        none = document.getElementById("no-results"),
        items = Array.prototype.slice.call(list.children);
    function apply(push) {
      var query = norm(q ? q.value : ""), shown = 0;
      items.forEach(function (li) {
        var hay = norm(li.dataset.search);
        var ok = (!query || query.split(" ").every(function (w) { return hay.indexOf(w) !== -1; })) &&
                 (!ft || !ft.value || li.dataset.territory === ft.value) &&
                 (!fo || !fo.value || li.dataset.occupation === fo.value);
        li.hidden = !ok; if (ok) shown++;
      });
      if (count) count.textContent = shown + " / " + items.length;
      if (none) none.hidden = shown !== 0;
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
      var d = new FormData(form), lines = ["Surxon vohasi — nomzod tavsiyasi", ""];
      d.forEach(function (v, k) { lines.push(k + ": " + String(v).replace(/[<>&]/g, "")); });
      var blob = new Blob([lines.join("\n")], {type: "text/plain;charset=utf-8"});
      var a = document.createElement("a");
      a.href = URL.createObjectURL(blob); a.download = "nomzod.txt"; a.click();
      URL.revokeObjectURL(a.href);
    });
  }
})();
// Mahalla layer toggle on the B&W map
(function(){var t=document.getElementById("toggle-mahalla");if(!t)return;
 t.addEventListener("change",function(){document.querySelectorAll(".mahalla-layer").forEach(function(g){g.style.display=t.checked?"":"none";});});})();
// Contribution form: prefilled GitHub issue or local draft download
(function(){
 var form=document.getElementById("contrib-form"); if(!form) return;
 function text(){
  var d=new FormData(form), g=function(k){return String(d.get(k)||"").trim();};
  return {title:"Taklif: "+g("name"),
   body:["## Shaxs",g("name")+(g("birth_year")?" ("+g("birth_year")+")":""),"",
    "## Tug'ilgan joyi",g("territory")+(g("settlement")?", "+g("settlement"):""),"",
    "## Soha",g("field"),"","## Tarjimayi holi",g("biography"),"",
    "## Asosiy yutuqlari",g("achievements"),"","## Manbalar",g("sources"),"",
    g("suggester")?"Taklif qiluvchi: "+g("suggester"):""].join("\n")};
 }
 form.addEventListener("submit",function(e){e.preventDefault();var t=text();
  window.open("https://github.com/Sobirbe/Surxonim-farzandlari/issues/new?title="+
   encodeURIComponent(t.title)+"&body="+encodeURIComponent(t.body),"_blank");});
 var dl=document.getElementById("contrib-download");
 if(dl) dl.addEventListener("click",function(){var t=text();
  var blob=new Blob([t.title+"\n\n"+t.body],{type:"text/plain;charset=utf-8"});
  var a=document.createElement("a");a.href=URL.createObjectURL(blob);
  a.download="taklif.txt";a.click();URL.revokeObjectURL(a.href);});
})();
// Contribution by email
(function(){var b=document.getElementById("contrib-email"),form=document.getElementById("contrib-form");
 if(!b||!form) return;
 b.addEventListener("click",function(){var d=new FormData(form),g=function(k){return String(d.get(k)||"").trim();};
  var body=["Shaxs: "+g("name")+(g("birth_year")?" ("+g("birth_year")+")":""),
   "Tug'ilgan joyi: "+g("territory")+(g("settlement")?", "+g("settlement"):""),
   "Soha: "+g("field"),"","Tarjimayi holi:\n"+g("biography"),"",
   "Asosiy yutuqlari:\n"+g("achievements"),"","Manbalar:\n"+g("sources"),
   g("suggester")?"\nTaklif qiluvchi: "+g("suggester"):""].join("\n");
  location.href="mailto:sobirbek@gmail.com?subject="+encodeURIComponent("Taklif: "+g("name"))+
   "&body="+encodeURIComponent(body);});})();
// Map: district panel + mahalla toggle
(function(){
 var panel=document.getElementById("district-panel");
 var toggle=document.getElementById("toggle-mahalla");
 if(toggle) toggle.addEventListener("change",function(){document.body.classList.toggle("show-mahalla",toggle.checked);});
 if(!panel||!window.DISTRICT_DATA) return;
 function show(id){
  var d=window.DISTRICT_DATA[id]; if(!d) return;
  document.querySelectorAll(".dist-btn").forEach(function(b){b.classList.toggle("sel",b.dataset.district===id);});
  document.querySelectorAll(".bw-district").forEach(function(p){p.classList.toggle("sel",p.dataset.district===id);});
  var occ=d.occ.map(function(o){return "<li>"+o[0]+" <span class='count'>"+o[1]+"</span></li>";}).join("");
  var ppl=d.people.map(function(p){return "<li><a href='"+p.url+"'>"+p.name+"</a> <span class='small'>"+p.meta+"</span></li>";}).join("");
  panel.innerHTML="<h2>"+d.name+"</h2><p class='lede'>"+d.count+" tarjimai hol</p><ul class='terr-list'>"+occ+"</ul><ul class='terr-list'>"+ppl+"</ul><p><a href='"+d.url+"'>"+window.VIEW_ALL+" →</a></p>";
  history.replaceState(null,"","#"+id);
 }
 document.querySelectorAll(".dist-btn").forEach(function(b){b.addEventListener("click",function(){show(b.dataset.district);});});
 document.querySelectorAll(".bw-district").forEach(function(p){
  p.addEventListener("click",function(e){e.preventDefault();show(p.dataset.district);});
 });
 window.addEventListener("hashchange",function(){var h=location.hash.slice(1);if(window.DISTRICT_DATA[h]){show(h);panel.scrollIntoView({behavior:"smooth",block:"start"});}});
 var first=location.hash.slice(1);
 show(window.DISTRICT_DATA[first]?first:Object.keys(window.DISTRICT_DATA).sort(function(a,b){return window.DISTRICT_DATA[b].count-window.DISTRICT_DATA[a].count;})[0]);
})();
// Sightseeing discovery filters
(function(){
 var grid=document.getElementById("sight-grid"); if(!grid) return;
 var q=document.getElementById("sight-q"), dist=document.getElementById("sight-dist"), cat="";
 function norm(s){return (s||"").toLowerCase().replace(/[öğşç']/g,function(c){return {"ö":"o","ğ":"g","ş":"s","ç":"c","'":""}[c];});}
 function apply(){
  var needle=norm(q?q.value:""), shown=0;
  grid.querySelectorAll(".story-card").forEach(function(card){
   var ok=(!cat||card.dataset.cat===cat)&&(!dist||!dist.value||card.dataset.district===dist.value)
     &&(!needle||norm(card.dataset.search).indexOf(needle)>-1||norm(card.textContent).indexOf(needle)>-1);
   card.style.display=ok?"":"none"; if(ok)shown++;
  });
  document.getElementById("sight-none").hidden=shown>0;
 }
 if(q)q.addEventListener("input",apply); if(dist)dist.addEventListener("change",apply);
 document.querySelectorAll(".cat-tile").forEach(function(b){b.addEventListener("click",function(){
  cat=(cat===b.dataset.cat)?"":b.dataset.cat;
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

document.querySelectorAll('[data-storycat]').forEach(b=>b.onclick=()=>{document.querySelectorAll('.story-card').forEach(c=>c.style.display=(b.dataset.storycat=='all'||c.dataset.cat==b.dataset.storycat)?'':'none')});
var rs=document.getElementById('random-story');if(rs)rs.onclick=()=>{var l=[...document.querySelectorAll('.story-card a')];location.href=l[Math.floor(Math.random()*l.length)].href};

window.zoomMap=function(btn,f){var svg=btn.parentElement.nextElementSibling,g=svg.querySelector('.map-g');var z=parseFloat(g.dataset.z||1)*f;z=Math.max(.6,Math.min(4,z));g.dataset.z=z;g.setAttribute('transform','translate('+(400-400*z)+' '+(310-310*z)+') scale('+z+')');};
