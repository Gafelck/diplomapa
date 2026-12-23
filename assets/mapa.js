// Mapa interativo: filtros, zoom no estado e números por município.
// Os dados vêm da pasta "dados" e só são baixados quando a pessoa precisa deles.
{
const $=id=>document.getElementById(id),nf=new Intl.NumberFormat('pt-BR'),num=x=>nf.format(x);
const pc=(x,c=1)=>(x*100).toLocaleString('pt-BR',{minimumFractionDigits:c,maximumFractionDigits:c})+'%';
const CORES=['#2be3f5','#1ba3c6','#17698f','#12425f'],VAZIO='#0a1a2c',N=6;
const raiz=document.currentScript.src.replace(/assets\/mapa\.js.*/,'');
const el=(t,a={},...f)=>{const e=document.createElement(t);for(const k in a)a[k]!=null&&e.setAttribute(k,a[k]);e.append(...f);return e};
const NS='http://www.w3.org/2000/svg',svgEl=(t,a={})=>{const e=document.createElementNS(NS,t);for(const k in a)e.setAttribute(k,a[k]);return e};

const pedidos={};
const baixar=nome=>pedidos[nome]??=new Promise((ok,erro)=>{const s=el('script',{src:raiz+'dados/'+nome+'.js'});
  s.onload=()=>ok(window.DM[nome]);s.onerror=()=>{delete pedidos[nome];s.remove();erro(Error(nome))};document.head.append(s)});

// ---------- estado da tela (também fica no endereço, para dar para compartilhar) ----------
let B,anos,e,vez=0;
const padrao=()=>({uf:'',mun:'',curso:'',ano:anos.at(-1),rede:'',mod:''});
const lerEndereco=()=>{const p=new URLSearchParams(location.hash.slice(1)),n=padrao();
  for(const k in n)if(p.get(k))n[k]=p.get(k);
  n.ano=anos.includes(+n.ano)?+n.ano:anos.at(-1);if(!Object.hasOwn(B.ufs,n.uf))n.uf=n.mun='';
  if(!B.cursos.some(c=>c[1]===n.curso))n.curso='';if(!['pub','pri'].includes(n.rede))n.rede='';if(!['1','2','3'].includes(n.mod))n.mod='';return n};
const gravarEndereco=novo=>{const p=new URLSearchParams(),d=padrao();for(const k in e)if(String(e[k])!==String(d[k]))p.set(k,e[k]);
  const u='#'+p;if(u!==(location.hash||'#'))history[novo?'pushState':'replaceState'](null,'',p.size?u:location.pathname+location.search)};
const mudar=(m,novo=false)=>{Object.assign(e,m);gravarEndereco(novo);desenhar()};

// ---------- contas ----------
const passa=k=>{const c=k%N,pub=c>=3,m=c%3+1;return(!e.rede||(e.rede==='pub')===pub)&&(!e.mod||+e.mod===m)};
const noAno=(p=[],ano=e.ano)=>{const a=anos.indexOf(ano);let t=0;for(let i=0;i<p.length;i+=2)if((p[i]/N|0)===a&&passa(p[i]))t+=p[i+1];return t};
const serie=(p=[],filtro=()=>true)=>{const v=anos.map(()=>0);for(let i=0;i<p.length;i+=2)if(passa(p[i])&&filtro(p[i]))v[p[i]/N|0]+=p[i+1];return v};
const ordenar=l=>l.filter(x=>x.v>0).sort((a,b)=>b.v-a.v||a.n.localeCompare(b.n,'pt-BR'));
const faixas=()=>e.uf?[3,10,30]:[3,8,16];
const cor=p=>{const f=faixas();return CORES[p<=f[0]?0:p<=f[1]?1:p<=f[2]?2:3]};

// ---------- mapa ----------
const svg=document.querySelector('#mapa svg'),VB=svg.getAttribute('viewBox').split(' ').map(Number);
const gMun=svgEl('g',{class:'muns',transform:'scale(.01)'}),gNomes=svgEl('g',{class:'nomes','aria-hidden':'true'});svg.append(gMun,gNomes);
let vista=VB.slice(),quadro=0,ufNoMapa='',caixas={};
const parado=matchMedia('(prefers-reduced-motion:reduce)').matches;
const zoom=alvo=>{cancelAnimationFrame(quadro);const de=vista.slice(),t0=performance.now(),dur=parado||document.hidden?0:550;
  const passo=t=>{const f=dur?Math.min(1,Math.max(0,(t-t0)/dur)):1,s=f<.5?4*f*f*f:1-Math.pow(-2*f+2,3)/2;
    vista=alvo.map((x,i)=>de[i]+(x-de[i])*s);svg.setAttribute('viewBox',vista.map(x=>x.toFixed(3)).join(' '));if(f<1)quadro=requestAnimationFrame(passo)};
  dur?quadro=requestAnimationFrame(passo):passo(t0)};
const enquadrar=c=>{const m=1.1,r=VB[2]/VB[3];let w=c.width*m,h=c.height*m;if(w/h>r)h=w/r;else w=h*r;return[c.x+c.width/2-w/2,c.y+c.height/2-h/2,w,h]};
const ufs=[...svg.querySelectorAll('.ufs a')];
for(const a of ufs)a.addEventListener('click',ev=>{ev.preventDefault();mudar({uf:a.dataset.uf,mun:''},true)});

const pintarBrasil=pos=>{for(const a of ufs){const u=a.dataset.uf,p=pos[u],t=B.ufs[u].n+': '+(p?num(p.v)+' formados ('+p.p+'º)':'nenhum formado');
    const c=p?cor(p.p):VAZIO;a.firstChild.setAttribute('fill',c);a.setAttribute('aria-label',t);a.querySelector('title').textContent=t;
    svg.querySelector('.siglas text[data-uf='+u+']:not(.externa)')?.classList.toggle('escura',c===CORES[0]||c===CORES[1])}};
const pintarEstado=(formas,pos,mun)=>{
  if(ufNoMapa!==e.uf){gMun.textContent='';caixas={};
    for(const c in formas){const p=svgEl('path',{d:formas[c][1],'data-c':c,tabindex:-1});p.append(svgEl('title'));gMun.append(p)}
    ufNoMapa=e.uf;for(const p of gMun.children){const b=p.getBBox();caixas[p.dataset.c]=[(b.x+b.width/2)/100,(b.y+b.height/2)/100]}
    const b=gMun.getBBox();zoom(enquadrar({x:b.x/100,y:b.y/100,width:b.width/100,height:b.height/100}))}
  for(const p of gMun.children){const c=p.dataset.c,x=pos[c];p.setAttribute('fill',x?cor(x.p):VAZIO);p.classList.toggle('sel',c===e.mun);
    p.firstChild.textContent=(mun[c]?.[0]||formas[c][0])+': '+(x?num(x.v)+' formados ('+x.p+'º)':'nenhum formado')}
  const sel=gMun.querySelector('.sel');if(sel)gMun.append(sel);
  gNomes.textContent='';const alvo=Object.keys(pos).filter(c=>pos[c].p<=3&&caixas[c]);if(e.mun&&caixas[e.mun]&&!alvo.includes(e.mun))alvo.unshift(e.mun);
  // nomes só onde cabem, sem um por cima do outro
  const b=gMun.getBBox(),q=enquadrar({x:0,y:0,width:b.width/100,height:b.height/100})[3]/svg.getBoundingClientRect().height,postos=[];
  alvo.sort((a,c)=>(c===e.mun)-(a===e.mun)||pos[a].p-pos[c].p);
  for(const c of alvo){const[x,y]=caixas[c],n=mun[c]?.[0]||formas[c][0],w=n.length*7.5*q,h=15*q;
    if(postos.some(o=>Math.abs(o.x-x)<(o.w+w)/2&&Math.abs(o.y-y)<h))continue;postos.push({x,y,w});
    const meio=b.x/100+b.width/200,t=svgEl('text',{x,y,'font-size':(13*q).toFixed(3),'stroke-width':(3.5*q).toFixed(3),'text-anchor':x>meio+b.width/300?'end':x<meio-b.width/300?'start':'middle'});t.textContent=n;gNomes.append(t)}};
gMun.addEventListener('click',ev=>{const c=ev.target.closest('path')?.dataset.c;if(c)mudar({mun:c===e.mun?'':c},true)});
// o nome do lugar aparece enquanto o mouse passa
const dica=$('mapa-dica');
svg.addEventListener('pointermove',ev=>{if(ev.pointerType!=='mouse')return;const t=ev.target.closest('path')?.querySelector('title');dica.hidden=!t;if(!t)return;
  dica.textContent=t.textContent;const r=$('mapa').getBoundingClientRect(),x=ev.clientX-r.left;dica.style.cssText='top:'+(ev.clientY-r.top+16)+'px;'+(x>r.width/2?'right:'+(r.width-x)+'px':'left:'+x+'px')});
svg.addEventListener('pointerleave',()=>dica.hidden=true);

// ---------- listas e gráfico ----------
const barras=(itens,total,clique,limite=10)=>{const caixa=el('div');if(!itens.length){caixa.append(el('p',{class:'sub'},'Nenhum formado com esses filtros.'));return caixa}
  const ol=el('ol',{class:'barras'}),mostrar=(de,ate)=>itens.slice(de,ate).forEach((x,i)=>{
    const b=el('button',{type:'button',class:'elo','aria-pressed':x.sel?'true':null},(de+i+1)+'. '+x.n);b.onclick=()=>clique(x);
    ol.append(el('li',x.sel?{class:'sel'}:{},el('span',{},b),el('span',{class:'v'},num(x.v),el('small',{},pc(x.v/total))),
      el('span',{class:'t'},el('i',{style:'width:'+(x.v/itens[0].v*100).toFixed(1)+'%'}))))});
  mostrar(0,limite);caixa.append(ol);
  if(itens.length>limite){const m=el('button',{type:'button',class:'mais'},'Ver todos ('+num(itens.length)+')');m.onclick=()=>{mostrar(limite,itens.length);m.remove()};caixa.append(m)}
  return caixa};
const curto=v=>v>=1e6?(v/1e6).toLocaleString('pt-BR',{maximumFractionDigits:1})+' mi':v>=1e3?(v/1e3).toLocaleString('pt-BR',{maximumFractionDigits:1})+' mil':v.toLocaleString('pt-BR');
const linhas=series=>{const maior=Math.max(4,...series.flatMap(s=>s.v)),d=10**Math.floor(Math.log10(maior)),k=[1,1.5,2,3,4,5,6,8,10].find(k=>k*d>=maior),topo=k*d,passos=[1.5,3,6].includes(k)?3:4,fim=anos.length-1;
  const g=el('div',{class:'linha',tabindex:0,role:'img','aria-label':'Formados por ano. Use as setas para ver cada ano.'}),area=el('div',{class:'area'});
  let s='<svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">';
  for(let i=0;i<=passos;i++){const y=100-100*i/passos;s+=`<line x1="0" x2="100" y1="${y}" y2="${y}"/>`}
  for(const x of series)s+=`<path stroke="${x.cor}" d="M${x.v.map((v,i)=>i*100/fim+' '+(100-v/topo*100).toFixed(2)).join('L')}"/>`;
  area.innerHTML=s+'</svg>';
  for(let i=0;i<=passos;i++)area.append(el('span',{class:'y',style:'top:'+(100-100*i/passos)+'%'},curto(topo*i/passos)));
  for(let a=anos.at(-1);a>=anos[0];a-=4)area.append(el('span',{class:'x',style:'left:'+(a-anos[0])*100/fim+'%'},String(a)));
  const i=anos.indexOf(e.ano);for(const x of series)area.append(el('span',{class:'pt',style:`left:${i*100/fim}%;top:${(100-x.v[i]/topo*100).toFixed(2)}%;background:${x.cor}`}));
  area.append(el('span',{class:'guia'}),el('div',{class:'dica'}));g.append(area);g.dataset.d=JSON.stringify({anos,series:series.map(({nome,v})=>({nome,v}))});
  const caixa=el('div');if(series.length>1){const ul=el('ul',{class:'leg'});for(const x of series)ul.append(el('li',{},el('i',{style:'background:'+x.cor}),x.nome));caixa.append(ul)}
  caixa.append(g);
  const linhasTab=anos.map((a,i)=>el('tr',{},el('td',{},String(a)),...(series.length>1?[el('td',{class:'n'},num(series.reduce((t,x)=>t+x.v[i],0)))]:[]),...series.map(x=>el('td',{class:'n'},num(x.v[i])))));
  caixa.append(el('details',{},el('summary',{},'Ver os números ano a ano'),el('div',{class:'rola'},el('table',{},el('thead',{},el('tr',{},el('th',{},'Ano'),...(series.length>1?[el('th',{class:'n'},'Total')]:[]),...series.map(x=>el('th',{class:'n'},x.nome)))),el('tbody',{},...linhasTab)))));
  window.ligarLinha(g);return caixa};

// ---------- desenha tudo de novo a cada mudança ----------
const preencher=(s,itens,valor)=>{const chave=itens.map(i=>i[0]).join();if(s.dataset.k!==chave){s.textContent='';for(const[v,t]of itens)s.append(el('option',{value:v},t));s.dataset.k=chave}s.value=valor};
async function desenhar(){
  const minha=++vez,ci=B.cursos.findIndex(c=>c[1]===e.curso),temCurso=ci>=0;
  const aviso=setTimeout(()=>{if(minha===vez)$('painel').setAttribute('aria-busy','true')},150);
  let E,formas,cubo,porUf;
  try{[E,formas,cubo,porUf]=await Promise.all([e.uf?baixar('estados/'+e.uf):0,e.uf?baixar('contornos/'+e.uf):0,e.uf&&(temCurso||e.mun)?baixar('municipios/'+e.uf):0,temCurso?baixar('brasil/cursos-'+ci%10):0])}
  catch{if(minha===vez){clearTimeout(aviso);$('painel').removeAttribute('aria-busy');$('erro').hidden=false}return}
  if(minha!==vez){clearTimeout(aviso);return}
  clearTimeout(aviso);$('painel').removeAttribute('aria-busy');$('erro').hidden=true;
  if(e.mun&&!E.mun[e.mun]&&!formas[e.mun]){e.mun='';gravarEndereco()}
  const nomeMun=c=>E.mun[c]?.[0]||formas[c][0],uf=B.ufs[e.uf],curso=temCurso?B.cursos[ci][0]:'';

  // filtros
  preencher($('f-uf'),[['','Brasil inteiro'],...Object.entries(B.ufs).sort((a,b)=>a[1].n.localeCompare(b[1].n,'pt-BR')).map(([s,u])=>[s,u.n])],e.uf);
  preencher($('f-mun'),e.uf?[['','Todos'],...[...new Set([...Object.keys(E.mun),e.mun].filter(Boolean))].map(c=>[c,nomeMun(c)]).sort((a,b)=>a[1].localeCompare(b[1],'pt-BR'))]:[['','Escolha um estado']],e.mun);$('f-mun').disabled=!e.uf;
  $('f-curso').value=e.curso;$('f-ano').value=e.ano;$('f-ano-num').textContent=e.ano;
  for(const k of['rede','mod'])for(const b of document.querySelectorAll(`[data-f=${k}]`))b.setAttribute('aria-pressed',String(b.value===e[k]));
  $('limpar').hidden=!Object.entries(padrao()).some(([k,v])=>String(e[k])!==String(v));

  // números do lugar escolhido
  const totLugar=e.mun?E.mun[e.mun]?.[1]:e.uf?B.tot[e.uf]:Object.values(B.tot).flat();
  const doLugar=!temCurso?totLugar:e.mun?cubo[ci]?.[e.mun]:e.uf?E.cur[ci]:B.cur[ci];
  const s=serie(doLugar),i=anos.indexOf(e.ano),v=s[i],lugar=e.mun?`em ${nomeMun(e.mun)} (${e.uf})`:e.uf?uf.p+' '+uf.n:'no Brasil';
  $('titulo').textContent=(temCurso?'Formados em '+curso+' ':'Formados na graduação ')+lugar;$('valor').textContent=num(v);
  const partes=['em '+e.ano,e.rede&&(e.rede==='pub'?'na rede pública':'na rede privada'),e.mod&&{1:'em cursos presenciais',2:'a distância (EaD)',3:'em cursos semipresenciais'}[e.mod]].filter(Boolean);
  const ant=s[i-1],dif=ant?v/ant-1:0;$('contexto').textContent=(v===1?'pessoa formada ':'pessoas formadas ')+partes.join(', ')+(i&&ant>=20?`. ${dif===0?'Mesmo número de':pc(Math.abs(dif))+(dif>0?' mais do que':' menos do que')+' em'} ${e.ano-1}`.replace('de em','de')+'.':'.');
  const pag=$('pagina'),alvo=e.uf&&!temCurso?['estados/'+uf.u,'Ver a página completa '+({no:'do',na:'da',em:'de'})[uf.p]+' '+uf.n]:temCurso&&B.cursos[ci][2]?['cursos/'+B.cursos[ci][1],'Ver a página completa de '+curso]:0;
  pag.hidden=!alvo;if(alvo){pag.firstChild.href=raiz+alvo[0]+'.html';pag.firstChild.textContent=alvo[1]}

  // mapa
  const lugares=ordenar(e.uf?Object.keys(E.mun).map(c=>({c,n:nomeMun(c),v:noAno(temCurso?cubo[ci]?.[c]:E.mun[c][1]),sel:c===e.mun})):Object.keys(B.ufs).map(u=>({c:u,n:B.ufs[u].n,v:noAno(temCurso?porUf[ci]?.[u]:B.tot[u])})));
  const pos=Object.fromEntries(lugares.map((x,i)=>[x.c,{v:x.v,p:i+1}]));
  svg.classList.toggle('perto',!!e.uf);for(const a of ufs)a.classList.toggle('foco',a.dataset.uf===e.uf);$('voltar').hidden=!e.uf;$('voltar').textContent=e.mun?'← '+uf.n:'← Brasil';
  if(e.uf)pintarEstado(formas,pos,E.mun);else{if(ufNoMapa){ufNoMapa='';gMun.textContent=gNomes.textContent='';zoom(VB)}pintarBrasil(pos)}
  const f=faixas(),q=[`1º ao ${f[0]}º`,`${f[0]+1}º ao ${f[1]}º`,`${f[1]+1}º ao ${f[2]}º`,`${f[2]+1}º em diante`,'nenhum'];
  $('legenda').replaceChildren(...q.map((t,i)=>el('li',{},el('i',{style:'background:'+(CORES[i]||VAZIO)+(i>2?';border:1px solid #5d8099':'')}),t)));
  $('ajuda').textContent=e.uf==='DF'?'O INEP trata o Distrito Federal como um município só.':e.uf?'Toque em um município para ver os números dele.':'Toque em um estado para dar zoom e ver os municípios.';

  // listas
  const totalLugares=noAno(temCurso?(e.uf?E.cur[ci]:B.cur[ci]):e.uf?B.tot[e.uf]:Object.values(B.tot).flat())||1;
  $('t-lugares').textContent=(e.uf?`Municípios ${({no:'do',na:'da',em:'de'})[uf.p]} ${uf.n}`:'Estados')+' que mais formam'+(temCurso?' em '+curso:'');
  $('lugares').replaceChildren(barras(lugares,totalLugares,x=>{mudar(e.uf?{mun:x.sel?'':x.c}:{uf:x.c,mun:''},true);$('painel').scrollIntoView({behavior:parado?'auto':'smooth'})}));
  const cs=ordenar(B.cursos.map((c,k)=>({c:c[1],n:c[0],sel:k===ci,v:noAno(e.mun?cubo?.[k]?.[e.mun]:e.uf?E.cur[k]:B.cur[k])})));
  $('t-cursos').textContent='Cursos que mais formam '+lugar;
  $('cursos').replaceChildren(barras(cs,noAno(totLugar)||1,x=>{mudar({curso:x.sel?'':x.c},true);$('painel').scrollIntoView({behavior:parado?'auto':'smooth'})}));

  // histórico
  $('t-hist').textContent=`Histórico, de ${anos[0]} a ${anos.at(-1)}`;
  const pub=k=>k%N>=3,nomeRede=e.rede==='pub'?'Rede pública':'Rede privada';
  $('hist').replaceChildren(linhas(e.rede?[{nome:nomeRede,cor:e.rede==='pub'?'#2a62b4':'#0f9bb3',v:s}]:[{nome:'Rede privada',cor:'#0f9bb3',v:serie(doLugar,k=>!pub(k))},{nome:'Rede pública',cor:'#2a62b4',v:serie(doLugar,pub)}]));
}

baixar('brasil/resumo').then(d=>{B=d;anos=B.anos;e=lerEndereco();
  preencher($('f-curso'),[['','Todos os cursos'],...B.cursos.map(c=>[c[1],c[0]])],'');
  Object.assign($('f-ano'),{min:anos[0],max:anos.at(-1)});if(!B.semi)document.querySelector('[data-f=mod][value="3"]').remove();
  $('f-uf').onchange=x=>mudar({uf:x.target.value,mun:''},true);$('f-mun').onchange=x=>mudar({mun:x.target.value},true);$('f-curso').onchange=x=>mudar({curso:x.target.value},true);
  $('f-ano').oninput=x=>mudar({ano:+x.target.value});
  for(const b of document.querySelectorAll('[data-f]'))b.onclick=()=>mudar({[b.dataset.f]:b.value});
  $('limpar').onclick=()=>mudar(padrao(),true);$('voltar').onclick=()=>mudar(e.mun?{mun:''}:{uf:''},true);
  $('tentar').onclick=desenhar;
  addEventListener('popstate',()=>{e=lerEndereco();desenhar()});
  $('painel').classList.add('pronto');desenhar()}).catch(()=>{$('erro').hidden=false;$('tentar').onclick=()=>location.reload()});
}
