/* Bhugol & Beyond: Current affairs = current-affairs.json (entries published with each note) + the Google Sheet.
   Maps = Google Sheet. To connect a sheet: paste its "Publish to web" CSV link between the quotes below. */
var BB_CONFIG = {
  currentAffairsCsv: "https://docs.google.com/spreadsheets/d/e/2PACX-1vSzvQZtuMLBVMks70Eqjxmc0qPbjNQ0gSUukQZPUiFDglYoL24K82koVQsEfNJO2kTfWyEgFTHLbRWi/pub?gid=1151918036&single=true&output=csv",
  mapsCsv: "https://docs.google.com/spreadsheets/d/e/2PACX-1vSzvQZtuMLBVMks70Eqjxmc0qPbjNQ0gSUukQZPUiFDglYoL24K82koVQsEfNJO2kTfWyEgFTHLbRWi/pub?gid=1755294415&single=true&output=csv"
};
(function(){
  function parseCSV(t){
    var rows=[],row=[],f="",q=false,i,c;
    for(i=0;i<t.length;i++){c=t[i];
      if(q){ if(c=='"'){ if(t[i+1]=='"'){f+='"';i++;} else q=false; } else f+=c; }
      else if(c=='"') q=true;
      else if(c==','){row.push(f);f="";}
      else if(c=='\n'||c=='\r'){ if(c=='\r'&&t[i+1]=='\n')i++; row.push(f);rows.push(row);row=[];f=""; }
      else f+=c;
    }
    if(f!==""||row.length){row.push(f);rows.push(row);}
    if(!rows.length){var e=[];e.head=[];return e;}
    var head=rows[0].map(function(h){return h.trim().toLowerCase();});
    var out=rows.slice(1).filter(function(r){return r.join("").trim();}).map(function(r){
      var o={}; head.forEach(function(h,k){o[h]=(r[k]||"").trim();}); return o;});
    out.head=head; return out;
  }
  var MON=["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];
  function pDate(s){
    var m=/^(\d{4})-(\d{1,2})-(\d{1,2})/.exec(s); if(m) return new Date(+m[1],m[2]-1,+m[3]);
    m=/^(\d{1,2})[\/\-.](\d{1,2})[\/\-.](\d{4})/.exec(s); if(m) return new Date(+m[3],m[2]-1,+m[1]);
    var d=new Date(s); return isNaN(d)?null:d;
  }
  function fDate(d){return d?d.getDate()+" "+MON[d.getMonth()]+" "+d.getFullYear():"";}
  function esc(s){return String(s||"").replace(/[&<>"']/g,function(c){return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c];});}
  function safeUrl(u){u=(u||"").trim();return (/^https?:\/\//i.test(u)||/^notes\/[\w.-]+\.html$/.test(u))?u:"";}
  function img(u){
    var m=/\/d\/([\w-]{10,})/.exec(u||"")||/[?&]id=([\w-]{10,})/.exec(u||"");
    if(m&&/drive\.google|docs\.google/.test(u)) return "https://drive.google.com/thumbnail?id="+m[1]+"&sz=w1600";
    return safeUrl(u);
  }
  function fetchOne(url){
    if(!url) return Promise.resolve(null);
    return fetch(url,{cache:"no-store"}).then(function(r){if(!r.ok)throw 0;return r.text();}).then(parseCSV).catch(function(){return "error";});
  }
  function fetchSite(){
    return fetch("current-affairs.json",{cache:"no-store"}).then(function(r){if(!r.ok)throw 0;return r.json();})
      .then(function(a){return Array.isArray(a)?a:[];}).catch(function(){return [];});
  }
  /* The same item in both places (same note page or same headline) is shown once; the website entry wins. */
  function keys(o){
    var m=/notes\/([\w.-]+\.html)/.exec(o["full note"]||""),k=["h:"+String(o.headline||"").trim().toLowerCase()];
    if(m)k.push("n:"+m[1].toLowerCase()); return k;
  }
  function merge(site,sheet){
    var seen={};
    return site.concat(sheet||[]).filter(function(o){
      var k=keys(o); if(k.some(function(x){return seen[x];})) return false;
      k.forEach(function(x){seen[x]=1;}); return true;
    });
  }
  function ready(rows){
    rows.forEach(function(o){o._d=pDate(o.date||"");});
    return rows.sort(function(a,b){return (b._d||0)-(a._d||0);});
  }
  var both=null;
  function loadBoth(){
    if(both) return both;
    both=Promise.all([fetchOne(BB_CONFIG.currentAffairsCsv),fetchOne(BB_CONFIG.mapsCsv),fetchSite()]).then(function(r){
      var res={ca:null,maps:null,err:false};
      var site=r.pop();
      r.forEach(function(rows,i){
        if(rows==="error"){res.err=true;return;} if(!rows) return;
        var isMap=rows.head.indexOf("image link")>-1||(rows.head.indexOf("title")>-1&&rows.head.indexOf("headline")<0);
        var isCa=rows.head.indexOf("headline")>-1;
        var key=isMap?"maps":isCa?"ca":(i?"maps":"ca");
        res[key]=ready(rows);
      });
      if(site.length) res.ca=ready(merge(site,res.ca));
      return res;
    });
    return both;
  }
  function load(which,cb){
    loadBoth().then(function(res){var rows=res[which]; if(rows) cb(rows); else cb(null,res.err?"error":"none");});
  }
  function msg(el,kind,what){
    el.innerHTML='<p class="feedmsg">'+(kind=="none"?"The first "+what+" will appear here soon.":"Couldn\u2019t load the "+what+" right now. Please refresh in a minute.")+'</p>';
  }
  function caItem(o,full){
    var src=safeUrl(o.source);
    return '<article class="ca"><div class="cameta"><span class="cadate">'+esc(fDate(o._d)||o.date)+'</span>'+(o.category?'<span class="cat">'+esc(o.category)+'</span>':'')+'</div>'+
      '<h3>'+esc(o.headline)+'</h3>'+(o.summary?'<p>'+esc(o.summary)+'</p>':'')+
      (full&&o["why it matters"]?'<p class="why"><b>Why it matters:</b> '+esc(o["why it matters"])+'</p>':'')+
      (safeUrl(o["full note"])?'<p class="fullnote"><a class="btn small" href="'+esc(safeUrl(o["full note"]))+'"'+(/^notes\//.test(safeUrl(o["full note"]))?'':' target="_blank" rel="noopener"')+'>Read full note</a></p>':'')+
      (full&&src?'<p class="src"><a href="'+esc(src)+'" target="_blank" rel="noopener">Source</a></p>':'')+'</article>';
  }
  function mapItem(o){
    var u=img(o["image link"]),full=safeUrl(o["image link"]);
    return '<figure class="mapcard">'+(u?'<a href="'+esc(full||u)+'" target="_blank" rel="noopener"><img src="'+esc(u)+'" alt="'+esc(o.title)+'" loading="lazy"></a>':'')+
      '<figcaption><span class="cameta"><span class="cadate">'+esc(fDate(o._d)||o.date)+'</span>'+(o.topic?'<span class="cat">'+esc(o.topic)+'</span>':'')+'</span><b>'+esc(o.title)+'</b>'+(o.notes?'<span>'+esc(o.notes)+'</span>':'')+'</figcaption></figure>';
  }
  var caHome=document.getElementById("ca-home"), caPage=document.getElementById("ca-page"),
      mapHome=document.getElementById("maps-home"), mapPage=document.getElementById("maps-page");
  if(caHome||caPage) load("ca",function(rows,err){
    if(caHome){ if(!rows||!rows.length) msg(caHome,err||"none","current affairs"); else caHome.innerHTML=rows.slice(0,5).map(function(o){return caItem(o,false);}).join(""); }
    if(caPage){
      if(!rows||!rows.length){msg(caPage,err||"none","current affairs");return;}
      var cats=[];rows.forEach(function(o){if(o.category&&cats.indexOf(o.category)<0)cats.push(o.category);});
      var bar=document.getElementById("ca-filter"),q=document.getElementById("ca-search"),cur="";
      function draw(){
        var s=(q&&q.value||"").trim().toLowerCase(),last="",h="";
        rows.filter(function(o){return (!cur||o.category==cur)&&(!s||(o.headline+" "+o.summary+" "+(o["why it matters"]||"")).toLowerCase().indexOf(s)>-1);})
          .forEach(function(o){var d=fDate(o._d)||o.date; if(d!=last){h+='<h2 class="day">'+esc(d)+'</h2>';last=d;} h+=caItem(o,true);});
        caPage.innerHTML=h||'<p class="feedmsg">Nothing matches.</p>';
      }
      if(bar){bar.innerHTML=['<button type="button" aria-pressed="true" data-c="">All</button>'].concat(cats.map(function(c){return '<button type="button" aria-pressed="false" data-c="'+esc(c)+'">'+esc(c)+'</button>';})).join("");
        bar.addEventListener("click",function(e){var b=e.target.closest("button");if(!b)return;cur=b.getAttribute("data-c");
          [].forEach.call(bar.children,function(x){x.setAttribute("aria-pressed",x===b?"true":"false");});draw();});}
      if(q)q.addEventListener("input",draw);
      draw();
    }
  });
  if(mapHome||mapPage) load("maps",function(rows,err){
    [[mapHome,3],[mapPage,999]].forEach(function(p){ if(!p[0])return;
      if(!rows||!rows.length) msg(p[0],err||"none","maps"); else p[0].innerHTML=rows.slice(0,p[1]).map(mapItem).join(""); });
  });
})();
