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
(function(){
  var form=document.getElementById("book-form");
  if(!form)return;
  var date=document.getElementById("preferred-date");
  var treatment=document.getElementById("treatment");
  function pad(n){return (n<10?"0":"")+n}
  if(date){
    var now=new Date();
    date.min=now.getFullYear()+"-"+pad(now.getMonth()+1)+"-"+pad(now.getDate());
    date.addEventListener("input",function(){checkFriday(date);});
  }
  function checkFriday(input){
    if(!input.value){input.setCustomValidity("");return false}
    var d=new Date(input.value+"T00:00:00");
    var friday=d.getDay()===5;
    input.setCustomValidity(friday?"The office is closed on Friday. Please choose another day.":"");
    return friday;
  }
  var slug=new URLSearchParams(location.search).get("treatment");
  if(slug&&treatment&&treatment.querySelector('option[value="'+slug.replace(/"/g,"")+'"]')) treatment.value=slug;
  function errorFor(el){
    var id=el.getAttribute("aria-describedby");
    if(id) return document.getElementById(id.split(" ")[0]);
    var box=el.closest(".field,fieldset");
    return box?box.querySelector(".field-error"):null;
  }
  function show(el,msg){
    var err=errorFor(el);
    if(err){err.hidden=!msg;err.textContent=msg||"";}
    if(el.setAttribute) el.setAttribute("aria-invalid",msg?"true":"false");
  }
  function fieldMessage(el){
    if(el===date&&checkFriday(el)) return el.validationMessage;
    if(el.validity&&el.validity.valid) return "";
    if(el.id==="full-name") return "Please enter your full name.";
    if(el.id==="phone") return "Please enter a phone number.";
    if(el.id==="email") return "Please enter a valid email address.";
    if(el.id==="treatment") return "Please choose a treatment.";
    if(el.id==="preferred-date") return el.validationMessage||"Please choose a date.";
    if(el.name==="Visit") return "Please choose in person or virtual.";
    if(el.name==="Time window") return "Please choose a time window.";
    if(el.name==="Patient") return "Please tell us if you are a new or returning patient.";
    if(el.id==="consent") return "Please confirm you understand this is a request.";
    return "Please check this field.";
  }
  function groupControl(name){
    return form.querySelector('[name="'+name+'"]');
  }
  form.addEventListener("submit",function(e){
    var first=null;
    ["full-name","phone","email","treatment","preferred-date"].forEach(function(id){
      var el=document.getElementById(id);
      var msg=fieldMessage(el);
      show(el,msg);
      if(msg&&!first) first=el;
    });
    ["Visit","Time window","Patient"].forEach(function(name){
      var el=groupControl(name);
      var msg=el.validity.valid?"":fieldMessage(el);
      show(el,msg);
      if(msg&&!first) first=el;
    });
    var consent=document.getElementById("consent");
    var cmsg=fieldMessage(consent);
    show(consent,cmsg);
    if(cmsg&&!first) first=consent;
    if(first){e.preventDefault();first.focus();}
  });
  var nx=document.getElementById("book-next");
  if(nx&&location.protocol.indexOf("http")===0){var pre=/^\/churchill-center-redesign(\/|$)/.test(location.pathname)?"/churchill-center-redesign":"";nx.value=location.origin+pre+"/book/thanks/";}
})();
