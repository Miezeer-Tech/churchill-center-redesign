/* Reusable matched-video cards.
   Add a future video to VIDEOS, then place
   <div class="video-slot" data-video="the-id"></div>
   beside the bundle or service it covers.
   External cards open in a new tab. Use img only when it is that episode's own image. */
(function(){
  var root=document.body.getAttribute("data-root")||"";
  var VIDEOS={
    "nad-epoch":{
      href:"https://www.theepochtimes.com/epochtv/nad-powerful-molecule-for-energy-addiction-and-anti-aging-5690589",
      external:true,
      title:"NAD+: Powerful Molecule for Energy, Addiction and Anti-Aging",
      label:"Watch Dr. Churchill on Epoch TV",
      img:"assets/premium/video/nad-epoch.jpg",
      alt:"Dr. Dana Churchill on the Epoch TV episode about NAD+"
    },
    "detox-epoch":{
      href:"https://www.theepochtimes.com/epochtv/how-to-detox-the-right-way-from-mold-bacteria-and-heavy-metals-expert-talk-with-dr-dana-churchill-5673044",
      external:true,
      title:"How to Detox the Right Way From Mold, Bacteria, and Heavy Metals",
      label:"Watch Dr. Churchill on Epoch TV",
      img:"assets/premium/video/detox-epoch.jpg",
      alt:"Epoch TV episode image for How to Detox the Right Way"
    },
    "thyroid-epoch":{
      href:"https://www.theepochtimes.com/epochtv/some-people-just-cant-lose-weight-heres-why-thyroid-expert-talk-with-dr-dana-churchill-nd-5643580",
      external:true,
      title:"Some People Just Can't Lose Weight, Here's Why: Thyroid Expert Talk With Dr. Dana Churchill, ND",
      label:"Watch Dr. Churchill on Epoch TV",
      img:"assets/premium/video/thyroid-epoch.jpg",
      alt:"Dr. Dana Churchill on the Epoch TV thyroid expert talk"
    },
    "thyroid-talk":{
      href:"some-people-just-cant-lose-weight-heres-why-thyroid-expert-talk-with-dr-dana-churchill-nd-2/",
      external:false,
      title:"Some People Just Can’t Lose Weight – Here’s Why",
      label:"Watch Dr. Churchill’s thyroid talk",
      img:"",
      alt:""
    },
    "heart-talk":{
      href:"doctor-shares-why-his-patients-dont-have-heart-attacks-expert-talk-with-dana-churchill-nd/",
      external:false,
      title:"Doctor Shares Why His Patients Don’t Have Heart Attacks",
      label:"Watch Dr. Churchill’s heart talk",
      img:"",
      alt:""
    },
    "uti-webinar":{
      href:"urinary-tract-infections-utis/",
      external:false,
      title:"Webinar About Urinary Tract Infections (UTIs)",
      label:"Watch Dr. Churchill’s UTI webinar",
      img:"",
      alt:""
    }
  };
  function card(v){
    var a=document.createElement("a");
    a.className="video-card"+(v.img?"":" is-type");
    a.href=v.external?v.href:root+v.href;
    if(v.external){a.target="_blank";a.rel="noopener";}
    var media=document.createElement("span");
    media.className="video-media";
    if(v.img){
      var img=document.createElement("img");
      img.src=root+v.img;
      img.alt=v.alt||"";
      img.width=1920;
      img.height=1080;
      img.loading="lazy";
      img.decoding="async";
      media.appendChild(img);
    }else{
      var type=document.createElement("span");
      type.className="video-type";
      type.textContent=v.title;
      media.appendChild(type);
    }
    var play=document.createElement("span");
    play.className="video-play";
    play.setAttribute("aria-hidden","true");
    media.appendChild(play);
    var copy=document.createElement("span");
    copy.className="video-copy";
    var title=document.createElement("strong");
    title.textContent=v.title;
    var label=document.createElement("span");
    label.textContent=v.label;
    copy.appendChild(title);
    copy.appendChild(label);
    a.appendChild(media);
    a.appendChild(copy);
    return a;
  }
  document.querySelectorAll("[data-video]").forEach(function(slot){
    var v=VIDEOS[slot.getAttribute("data-video")];
    if(!v)return;
    slot.replaceChildren(card(v));
  });
})();
