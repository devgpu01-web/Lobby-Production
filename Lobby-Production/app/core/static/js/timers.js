// Server-anchored: remaining = expected_end_at - Date.now(). No counters to drift.
(function(){
  const pad=n=>String(Math.max(0,n)).padStart(2,'0'), fmt=s=>pad(Math.floor(s/3600))+':'+pad(Math.floor(s%3600/60))+':'+pad(s%60);
  let chimed=new Set(),ac;document.addEventListener("click",()=>{if(!ac)try{ac=new(window.AudioContext||webkitAudioContext)()}catch(e){}},{once:true});
  function beep(){if(!ac)return;try{const o=ac.createOscillator(),g=ac.createGain();o.frequency.value=880;g.gain.value=.06;o.connect(g);g.connect(ac.destination);o.start();o.stop(ac.currentTime+.25)}catch(e){}}
  function tick(){document.querySelectorAll('[data-timer]').forEach(el=>{
    const out=el.querySelector('[data-readout]'), start=Date.parse(el.dataset.start), end=el.dataset.end&&Date.parse(el.dataset.end), now=Date.now(), tv=out.hasAttribute('data-tv');
    let state='run';const fg=el.querySelector('.ring .fg');
    if(end){const rem=Math.round((end-now)/1000);
      if(rem<=0){state='up';out.textContent='TIME UP';
        if(!chimed.has(el.dataset.start)){chimed.add(el.dataset.start);beep()}}
      else{state=rem<300?'soon':'run';if(fg)fg.style.strokeDashoffset=151*(1-Math.max(0,rem*1000)/(end-start));out.textContent=tv&&rem<3600?Math.ceil(rem/60)+' MIN LEFT':fmt(rem)}}
    else{out.textContent=fmt(Math.round((now-start)/1000));if(fg)fg.style.strokeDashoffset=151*(1-((now-start)/1000%3600)/3600)}
    el.classList.remove('run','soon','up');el.classList.add(state);
    const b=el.querySelector('.state');if(b)b.textContent={run:'Running',soon:'Ending soon',up:'Time up'}[state];
  });const q=c=>document.querySelectorAll('[data-timer].'+c).length,s=(i,v)=>{const e=document.getElementById(i);if(e)e.textContent=v};s('n-soon',q('soon'));s('n-up',q('up'))}
  setInterval(tick,1000);document.addEventListener('htmx:afterSwap',tick);tick();
})();
