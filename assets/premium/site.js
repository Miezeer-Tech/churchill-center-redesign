(function(){
  var root=document.body.getAttribute("data-root")||"";
  var btn=document.querySelector(".menu-btn");
  var nav=document.getElementById("nav");
  if(btn&&nav){
    btn.addEventListener("click",function(){
      var open=nav.classList.toggle("open");
      btn.setAttribute("aria-expanded",open?"true":"false");
      btn.textContent=open?"Close":"Menu";
    });
    document.addEventListener("keydown",function(e){
      if(e.key==="Escape"&&nav.classList.contains("open")){
        nav.classList.remove("open");
        btn.setAttribute("aria-expanded","false");
        btn.textContent="Menu";
        btn.focus();
      }
    });
  }
  var dlg=document.querySelector("dialog.search");
  var openSearch=document.querySelector("[data-search-open]");
  if(dlg&&openSearch){
    openSearch.addEventListener("click",function(){dlg.showModal();var i=dlg.querySelector("input");if(i)i.focus();});
    var inp=dlg.querySelector("input"),res=dlg.querySelector(".search-res"),cnt=dlg.querySelector(".search-count"),idx=null;
    function esc(s){return String(s).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;","\"":"&quot;"}[c]})}
    inp.addEventListener("input",function(){
      var q=inp.value.trim().toLowerCase();
      if(q.length<2){res.innerHTML="";cnt.textContent="";return}
      (idx?Promise.resolve(idx):fetch(root+"assets/findability/search-index.json").then(function(r){return r.json()}).then(function(j){idx=j;return j})).then(function(I){
        var ws=q.split(/\s+/),out=[];
        I.forEach(function(p){
          var t=(p.t||"").toLowerCase(),x=((p.d||"")+" "+(p.x||"")).toLowerCase(),s=0;
          for(var i=0;i<ws.length;i++){
            if(t.indexOf(ws[i])>-1)s+=10;
            else if(x.indexOf(ws[i])>-1)s+=1;
            else{s=0;break}
          }
          if(s)out.push([s,p]);
        });
        out.sort(function(a,b){return b[0]-a[0]});
        cnt.textContent=out.length+(out.length===1?" page":" pages");
        res.innerHTML=out.slice(0,12).map(function(r){
          return '<a href="'+root+r[1].u+'">'+esc(r[1].t)+'<small>'+esc((r[1].d||"").slice(0,120))+'</small></a>';
        }).join("");
      }).catch(function(){cnt.textContent="Search is unavailable.";});
    });
  }
  function filt(){
    var grid=document.querySelector("[data-finder]");
    if(!grid)return;
    var rows=[].slice.call(grid.querySelectorAll(".finder-row"));
    var input=document.getElementById("fq");
    var chips=[].slice.call(document.querySelectorAll(".filters button"));
    var cnt=document.querySelector(".finder-count");
    var empty=document.querySelector(".finder-empty");
    var cat="";
    function run(){
      var q=(input&&input.value||"").trim().toLowerCase();
      var n=0;
      rows.forEach(function(row){
        var ok=(!cat||row.getAttribute("data-cat")===cat)&&(!q||q.split(/\s+/).every(function(w){return (row.getAttribute("data-k")||"").indexOf(w)>-1}));
        row.hidden=!ok;
        if(ok)n++;
      });
      if(cnt)cnt.textContent=n+(n===1?" treatment":" treatments");
      if(empty)empty.hidden=n>0;
    }
    chips.forEach(function(ch){
      ch.addEventListener("click",function(){
        chips.forEach(function(o){o.setAttribute("aria-pressed","false")});
        ch.setAttribute("aria-pressed","true");
        cat=ch.getAttribute("data-cat")||"";
        run();
      });
    });
    if(input)input.addEventListener("input",run);
    var u=new URLSearchParams(location.search);
    if(input&&u.get("q"))input.value=u.get("q");
    if(u.get("c")){
      chips.forEach(function(ch){if(ch.getAttribute("data-slug")===u.get("c"))ch.click();});
    }
    run();
  }
  filt();
})();
/* Scheduling URL from the live appointments page iframe: https://calendly.com/drdana707/ */
(function(){
  var CALENDLY_URL="https://calendly.com/drdana707/";
  var css=document.createElement("link");
  css.rel="stylesheet";
  css.href="https://assets.calendly.com/assets/external/widget.css";
  document.head.appendChild(css);
  var js=document.createElement("script");
  js.src="https://assets.calendly.com/assets/external/widget.js";
  js.async=true;
  document.head.appendChild(js);
  function openCalendly(url){
    if(window.Calendly&&Calendly.initPopupWidget){
      Calendly.initPopupWidget({url:url});
      return true;
    }
    return false;
  }
  document.addEventListener("click",function(e){
    var a=e.target.closest("a");
    if(!a)return;
    var href=a.getAttribute("href")||"";
    var calendly=href.match(/https?:\/\/calendly\.com\/[^\s"'#]+/);
    var book=/appointments\/?(?:index\.html)?(?:#.*)?$/.test(href);
    if(!calendly&&!book)return;
    var url=calendly?calendly[0]:CALENDLY_URL;
    if(openCalendly(url))e.preventDefault();
  });
})();
