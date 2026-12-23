{
const nf=new Intl.NumberFormat('pt-BR');
// gráficos de linha: mostra o valor do ano sob o mouse, dedo ou setas do teclado
window.ligarLinha=g=>{
  const d=JSON.parse(g.dataset.d),area=g.querySelector('.area'),guia=g.querySelector('.guia'),dica=g.querySelector('.dica');let atual=d.anos.length-1;
  const ver=i=>{atual=Math.max(0,Math.min(d.anos.length-1,i));const p=atual/(d.anos.length-1)*100;guia.style.cssText='display:block;left:'+p+'%';
    dica.textContent='';const b=document.createElement('b');b.textContent=d.anos[atual];dica.append(b);
    d.series.forEach(s=>{const l=document.createElement('div');l.textContent=(d.series.length>1?s.nome+': ':'')+nf.format(s.v[atual])+(d.series.length>1?'':' formados');dica.append(l)});
    dica.style.cssText='display:block;top:0;'+(p>55?'right:'+(100-p+2)+'%':'left:'+(p+2)+'%')};
  const sai=()=>{guia.style.display=dica.style.display='none'};
  const pos=e=>{const r=area.getBoundingClientRect();ver(Math.round((e.clientX-r.left)/r.width*(d.anos.length-1)))};
  area.addEventListener('pointermove',pos);area.addEventListener('pointerdown',pos);area.addEventListener('pointerleave',sai);
  g.addEventListener('keydown',e=>{if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();ver(atual+(e.key==='ArrowLeft'?-1:1))}});g.addEventListener('blur',sai);
};
document.querySelectorAll('.linha').forEach(window.ligarLinha);
// busca por curso ou estado
const campo=document.getElementById('busca');
if(campo&&window.BUSCA){
  const ul=document.getElementById('achados'),limpa=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
  const base=window.BUSCA.map(b=>({...b,k:limpa(b.n+' '+(b.o||''))}));
  const mostra=()=>{const q=limpa(campo.value.trim());ul.textContent='';ul.hidden=!q;if(!q)return;
    const partes=q.split(/\s+/),r=base.filter(b=>partes.every(p=>b.k.includes(p))).sort((a,b)=>((limpa(b.n)===q)-(limpa(a.n)===q))||(b.k.startsWith(q)-a.k.startsWith(q))||b.v-a.v).slice(0,8);
    if(!r.length){const li=document.createElement('li'),p=document.createElement('p');p.textContent='Não encontrei. Tente outro nome ou veja a lista de cursos.';li.append(p);ul.append(li)}
    for(const b of r){const li=document.createElement('li'),a=document.createElement('a'),s=document.createElement('span');a.href=b.u;a.textContent=b.n;s.textContent=nf.format(b.v);a.append(s);li.append(a);ul.append(li)}};
  campo.addEventListener('input',mostra);campo.addEventListener('focus',mostra);
  campo.addEventListener('keydown',e=>{if(e.key==='Enter'){const a=ul.querySelector('a');if(a)a.click()}if(e.key==='Escape')ul.hidden=true});
  document.addEventListener('pointerdown',e=>{if(!e.target.closest('.busca'))ul.hidden=true});
}
}
