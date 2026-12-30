(function(){
  document.querySelectorAll(".yt-play").forEach(function(btn){
    btn.addEventListener("click", function(){
      var id=btn.getAttribute("data-yt");
      var title=(btn.getAttribute("aria-label")||"").replace(/^Play /,"");
      var frame=btn.parentElement;
      var iframe=document.createElement("iframe");
      iframe.src="https://www.youtube-nocookie.com/embed/"+id+"?autoplay=1";
      iframe.title=title;
      iframe.setAttribute("allow","accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share");
      iframe.setAttribute("allowfullscreen","");
      iframe.setAttribute("referrerpolicy","strict-origin-when-cross-origin");
      frame.replaceChildren(iframe);
      iframe.focus();
    });
  });
  document.querySelectorAll("[data-tier-switch]").forEach(function(group){
    var buttons=[].slice.call(group.querySelectorAll("button[data-tier]"));
    var root=group.parentElement;
    function show(id){
      buttons.forEach(function(btn){
        var on=btn.getAttribute("data-tier")===id;
        btn.setAttribute("aria-selected",on?"true":"false");
        btn.tabIndex=on?0:-1;
      });
      root.querySelectorAll("[data-tier-panel]").forEach(function(panel){
        panel.classList.toggle("is-on", panel.getAttribute("data-tier-panel")===id);
      });
    }
    buttons.forEach(function(btn,i){
      btn.addEventListener("click",function(){show(btn.getAttribute("data-tier"));});
      btn.addEventListener("keydown",function(e){
        var next=i;
        if(e.key==="ArrowRight"||e.key==="ArrowDown") next=(i+1)%buttons.length;
        else if(e.key==="ArrowLeft"||e.key==="ArrowUp") next=(i-1+buttons.length)%buttons.length;
        else return;
        e.preventDefault();
        buttons[next].focus();
        show(buttons[next].getAttribute("data-tier"));
      });
    });
    var start=buttons.filter(function(b){return b.getAttribute("aria-selected")==="true";})[0]||buttons[0];
    if(start) show(start.getAttribute("data-tier"));
  });
})();
