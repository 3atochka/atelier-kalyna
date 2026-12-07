/* Звук (WebAudio, без файлів), вібрація й спалахи частинок. Налаштування лежать окремо від прогресу. */
const KalynaFX=(()=>{
  const OK='atelier-kalyna-opt',o={snd:1,vib:1};
  try{Object.assign(o,JSON.parse(localStorage.getItem(OK))||{})}catch(e){}
  const store=()=>{try{localStorage.setItem(OK,JSON.stringify(o))}catch(e){}};
  let ac=null;
  const ctx=()=>{
    if(!ac){const A=window.AudioContext||window.webkitAudioContext;if(!A)return null;try{ac=new A()}catch(e){return null}}
    if(ac.state==='suspended')ac.resume().catch(()=>{});
    return ac;
  };
  const tone=(a,f,t,d,type,v,to)=>{
    const s=a.createOscillator(),g=a.createGain();
    s.type=type;s.frequency.setValueAtTime(f,t);if(to)s.frequency.exponentialRampToValueAtTime(to,t+d);
    g.gain.setValueAtTime(.0001,t);g.gain.exponentialRampToValueAtTime(v,t+.012);g.gain.exponentialRampToValueAtTime(.0001,t+d);
    s.connect(g);g.connect(a.destination);s.start(t);s.stop(t+d+.03);
  };
  const hz=n=>523.25*2**(n/12),PENT=[0,2,4,7,9,12,14,16];
  const SND={
    tick:(a,t)=>tone(a,900,t,.04,'triangle',.04),
    drop:(a,t)=>tone(a,230,t,.09,'sine',.12,140),
    spawn:(a,t)=>{tone(a,320,t,.1,'sine',.12,720);tone(a,960,t+.05,.08,'triangle',.05)},
    coin:(a,t)=>{tone(a,1319,t,.09,'square',.035);tone(a,1760,t+.08,.16,'square',.035)},
    no:(a,t)=>tone(a,150,t,.16,'sawtooth',.06,100),
    serve:(a,t)=>{[0,4,7,12].forEach((n,i)=>tone(a,hz(n),t+i*.08,.18,'triangle',.12));SND.coin(a,t+.3)},
    merge:(a,t,l,max)=>{
      const n=PENT[Math.min(l-2,7)]||0;
      if(max)[0,4,7,12,16].forEach((s,i)=>tone(a,hz(n+s),t+i*.075,i>3?.5:.2,'triangle',.13));
      else{tone(a,hz(n),t,.18,'triangle',.14);tone(a,hz(n+7),t+.07,.24,'sine',.1)}
    }
  };
  const VIB={tick:0,drop:0,spawn:8,coin:10,no:[30],serve:[15,30,15],merge:12,crown:[20,40,30]};
  function play(kind,l,max){
    if(o.vib&&navigator.vibrate){const p=VIB[max?'crown':kind];if(p)try{navigator.vibrate(p)}catch(e){}}
    if(!o.snd||!SND[kind])return;
    const a=ctx();if(a)SND[kind](a,a.currentTime,l,max);
  }
  /* спалах частинок навколо прямокутника (клітинки чи лічильника) */
  const calm=()=>window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
  let layer=null;
  const SPARK='polygon(50% 0,62% 38%,100% 50%,62% 62%,50% 100%,38% 62%,0 50%,38% 38%)';
  function burst(r,cols,n,big){
    if(calm()||!Element.prototype.animate)return;
    if(!layer){layer=document.createElement('div');layer.id='fx';layer.style.cssText='position:fixed;inset:0;pointer-events:none;z-index:55;overflow:hidden';document.body.appendChild(layer)}
    if(layer.childElementCount>140)return;
    const cx=r.left+r.width/2,cy=r.top+r.height/2,R=r.width*(big?1.1:.75);
    if(big){
      const g=document.createElement('i'),s=r.width*.9;
      g.style.cssText=`position:absolute;left:${cx-s/2}px;top:${cy-s/2}px;width:${s}px;height:${s}px;border-radius:50%;border:3px solid ${cols[0]};box-shadow:0 0 14px ${cols[0]}`;
      layer.appendChild(g);
      g.animate([{transform:'scale(.4)',opacity:.95},{transform:'scale(1.9)',opacity:0}],{duration:650,easing:'ease-out'}).onfinish=()=>g.remove();
    }
    for(let i=0;i<n;i++){
      const d=document.createElement('i'),ang=(i/n)*6.283+Math.random()*.6,dist=R*(.6+Math.random()*.7),sz=(big?7:5)+Math.random()*5,sp=i%2;
      d.style.cssText=`position:absolute;left:${cx-sz/2}px;top:${cy-sz/2}px;width:${sz}px;height:${sz}px;background:${cols[i%cols.length]};${sp?'clip-path:'+SPARK+';width:'+sz*1.6+'px;height:'+sz*1.6+'px;margin:-'+sz*.3+'px':'border-radius:50%'}`;
      layer.appendChild(d);
      d.animate([{transform:'translate(0,0) scale(1) rotate(0)',opacity:1},{transform:`translate(${Math.cos(ang)*dist}px,${Math.sin(ang)*dist-8}px) scale(.2) rotate(${sp?160:0}deg)`,opacity:0}],{duration:480+Math.random()*320,easing:'cubic-bezier(.2,.7,.3,1)'}).onfinish=()=>d.remove();
    }
  }
  return {
    play,burst,unlock:ctx,
    get:k=>!!o[k],
    set:(k,v)=>{o[k]=v?1:0;store()},
    canVib:()=>!!navigator.vibrate
  };
})();
