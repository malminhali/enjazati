(() => {
  const form = document.getElementById('home-search');
  form?.addEventListener('submit', event => {
    const query = document.getElementById('home-q').value.trim();
    if (!query) return;
    event.preventDefault();
    // Fragment queries stay out of hosting access logs.
    location.assign(form.action + '#q=' + encodeURIComponent(query));
  });
})();
(() => {
 const box=document.querySelector('.spotlight');if(!box)return;
 const slides=[...box.querySelectorAll('.brand-slide')],tabs=[...box.querySelectorAll('.slide-tab')];
 const pause=document.getElementById('slide-pause'),position=document.getElementById('slide-position');
 const english=document.documentElement.lang==='en',reduce=matchMedia('(prefers-reduced-motion: reduce)');
 let index=0,playing=!reduce.matches,timer;
 function schedule(){clearInterval(timer);if(playing&&!document.hidden)timer=setInterval(()=>show((index+1)%slides.length,false),7000);}
 function label(){pause.textContent=english?(playing?'Pause slideshow':'Play slideshow'):(playing?'إيقاف الحركة':'تشغيل الحركة');}
 function show(next,manual=true){index=(next+slides.length)%slides.length;slides.forEach((s,i)=>s.hidden=i!==index);tabs.forEach((t,i)=>t.setAttribute('aria-pressed',String(i===index)));position.setAttribute('aria-live',manual?'polite':'off');position.textContent=`${index+1} / ${slides.length}`;if(manual){playing=false;label();}schedule();}
 tabs.forEach((tab,i)=>tab.addEventListener('click',()=>show(i)));
 document.getElementById('slide-next').addEventListener('click',()=>show(index+1));
 document.getElementById('slide-prev').addEventListener('click',()=>show(index-1));
 pause.addEventListener('click',()=>{playing=!playing;label();schedule();});
 box.addEventListener('mouseenter',()=>clearInterval(timer));box.addEventListener('mouseleave',schedule);
 box.addEventListener('focusin',e=>{if(e.target!==pause){playing=false;label();clearInterval(timer);}});
 document.addEventListener('visibilitychange',schedule);reduce.addEventListener('change',()=>{if(reduce.matches){playing=false;label();schedule();}});
 label();schedule();
})();
