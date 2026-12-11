(()=>{const tone=p=>p>=100?'#0f9d6b':p>=80?'#c98a00':'#d64545';
const run=()=>{document.querySelectorAll('.k').forEach(k=>{const b=k.querySelector('.v b');if(!b)return;const n=+(b.dataset.n||parseInt(b.textContent));const c=tone(n);
 k.style.setProperty('--c',c);b.style.color=c;if(!k.querySelector('.st-pill')){const s=document.createElement('span');s.className='st-pill';s.style.background=c;k.appendChild(s);}});
 document.querySelectorAll('.hero .big b').forEach(b=>{b.style.color=tone(+(b.dataset.n||parseInt(b.textContent)))});
 document.querySelectorAll('.hero').forEach(h=>{const b=h.querySelector('.big b');if(b)h.style.setProperty('--c',tone(+(b.dataset.n||parseInt(b.textContent))))});};
setTimeout(run,60);setTimeout(run,1300);})();
