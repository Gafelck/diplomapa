// Parte "Trabalho e salário" das páginas de curso: troca os números quando a pessoa escolhe um estado.
{
const {n:C,d:D,m:MESES}=JSON.parse(document.getElementById('t-dados').textContent),$=i=>document.getElementById(i),n=x=>x.toLocaleString('pt-BR');
const cargos=Object.keys(C);
const mostrar=()=>{
  const u=D[$('t-uf').value]||{},soma=i=>cargos.reduce((t,c)=>t+(u[c]?.[i]||0),0),a=soma(0),d=soma(1),s=a-d;
  $('t-a').textContent=n(a);$('t-d').textContent=n(d);$('t-s').textContent=n(Math.abs(s));$('t-r').textContent=s<0?'Empregos perdidos':'Empregos criados';
  const l=cargos.map(c=>[c,u[c]||[0,0]]).sort((x,y)=>y[1][0]-x[1][0]),com=l.filter(x=>x[1].length>2),sem=l.filter(x=>x[1].length<3).map(x=>C[x[0]][0].toLowerCase());
  // frases prontas, que mudam com o estado escolhido
  const lugar=$('t-uf').selectedOptions[0].dataset.l,um=cargos.length===1,onde=(um?'neste cargo ':'nestes cargos ')+lugar,emp=x=>`<b>${n(x)} ${x===1?'emprego':'empregos'}</b>`,f=[];
  if(!a)f.push(`Em ${MESES} meses, não houve contratações com carteira ${onde}.`);
  else if(s>0)f.push(`Em ${MESES} meses, ${s===1?'foi criado':'foram criados'} ${emp(s)} com carteira ${onde}. A área cresceu.`);
  else if(s<0)f.push(`Em ${MESES} meses, ${s===-1?'foi perdido':'foram perdidos'} ${emp(-s)} com carteira ${onde}. Mesmo assim, houve ${n(a)} ${a===1?'contratação':'contratações'}.`);
  else f.push(`Em ${MESES} meses, houve tantas contratações quanto saídas ${onde}. A área ficou do mesmo tamanho.`);
  if(com.length){const [c,v]=com[0];f.push(`${um?'':'O cargo com mais contratações é '}<b>${C[c][0]}</b>: metade começou ganhando até <b>R$ ${n(v[3])}</b>, e a outra metade, mais do que isso.`)}
  if(com.length>2){const [c,v]=com.reduce((x,y)=>y[1][3]>x[1][3]?y:x);if(c!==com[0][0])f.push(`O salário do meio mais alto da lista é o de <b>${C[c][0]}</b>: R$ ${n(v[3])}.`)}
  $('t-l').innerHTML=f.map(x=>`<li>${x}</li>`).join('');
  const M=Math.ceil(Math.max(5000,...com.map(x=>x[1][4]*1.05))/1000)*1000,p=x=>(x/M*100).toFixed(1)+'%';
  const ul=document.createElement('ul');ul.className='car';
  ul.innerHTML=com.map(([c,[q,,b,m,t]])=>`<li><div><strong>${C[c][0]}</strong><small>${C[c][1]}</small></div><div class="fx"><i style="left:${p(b)};width:${p(t-b)}"></i><u style="left:${p(m)}"></u><span style="${b/M>.45?'right:0':'left:'+p(b)}">de R$ ${n(b)} a R$ ${n(t)}</span></div><div class="s">R$ ${n(m)}<small>${n(q)} contratações</small></div></li>`).join('');
  $('t-c').replaceChildren(...(com.length?[ul]:[]));
  $('t-z').textContent=!sem.length?'':com.length?'Com menos de 100 contratações no período, pouco para mostrar um salário confiável: '+sem.join(', ')+'.':'Neste estado houve menos de 100 contratações por cargo no período, pouco para mostrar um salário confiável. '+(sem.length>1?'Cargos da área: ':'Cargo da área: ')+sem.join(', ')+'.'};
$('t-uf').onchange=mostrar;
document.querySelectorAll('.so-js').forEach(e=>e.classList.remove('so-js'));mostrar();
}
