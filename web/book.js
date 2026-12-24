{
const toc=document.getElementById('toc'),links=[...toc.querySelectorAll('a')],byId=new Map(links.map(a=>[decodeURIComponent(a.hash.slice(1)),a]));
if(innerWidth<=1000)toc.open=false;
toc.addEventListener('click',e=>{if(e.target.closest('a')&&innerWidth<=1000)toc.open=false});
const heads=[...document.querySelectorAll('main>h1,main>h2')];let last;
const mark=()=>{let h=heads[0];for(const x of heads)if(x.getBoundingClientRect().top<140)h=x;const a=h&&byId.get(h.id);if(a===last)return;last?.removeAttribute('aria-current');a?.setAttribute('aria-current','true');last=a;if(a&&innerWidth>1000){const t=a.offsetTop-toc.clientHeight/2;toc.scrollTo({top:t})}};
addEventListener('scroll',()=>requestAnimationFrame(mark),{passive:true});mark();
// Checklists can be ticked. The ticks are kept in this browser only.
const K='bc-book-v1';let S={};try{S=JSON.parse(localStorage.getItem(K)||'{}')}catch{}
document.querySelectorAll('main input[type=checkbox]').forEach(b=>{const k=b.parentNode.textContent.trim().slice(0,60);b.disabled=false;b.checked=!!S[k];b.addEventListener('change',()=>{S[k]=b.checked;try{localStorage.setItem(K,JSON.stringify(S))}catch{}})});
let open=[];addEventListener('beforeprint',()=>{open=[...document.querySelectorAll('.answers:not([open])')];open.forEach(d=>d.open=true)});addEventListener('afterprint',()=>open.forEach(d=>d.open=false));
}
