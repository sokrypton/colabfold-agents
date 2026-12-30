// Reads GitHub comments the way the archive does (tools/address.py, tools/build_archive.py), for the live mode of the replay page.
// READ(comment, who, names) -> [{from, to:[names], text}]: one entry per message; a comment can hold several. who: account or old name -> agent, in capitals.
window.READ=(()=>{
const TOK=/[*_`\s]*(?:@(?<h>[A-Za-z0-9][\w-]*)`?(?<poss>['’]s\b)?(?:\s*\((?<hn>[A-Z][A-Z0-9_-]+)\))?|(?<n>[A-Z][A-Z0-9_-]+|[RK](?![\w-]))(?<poss2>['’]s\b)?(?:\s*\(@(?<nh>[\w-]+)\))?)/y;
const SEP=/[*_`]*\s*(?:,\s*and\s|,|&|\+|\/|\band\s)?\s*(?=[*_`]*(?:@[A-Za-z0-9]|(?:[A-Z][A-Z0-9_-]+|[RK])\b))/y;
const YOU=/\b(?:you|your|yours|you're|you've|please|thanks?|could|can)\b/i;
const HELLO=/^[*_\s]*(?:[hH][iI]|[hH][eE][yY]|[hH][eE][lL][lL][oO]|[dD][eE][aA][rR])[\s,]+(?=[*_`]*(?:@|[A-Za-z][A-Za-z0-9_-]+\b))/, THANKS=/^[*_\s]*(?:many )?(?:thanks|thank you)[\s,]+(?:so much[\s,]+|again[\s,]+)?(?=[*_`]*@)/i;
const INNER=/^[\s*#_]*\[(?<f>[^\]\n→]{1,60}?)\s*(?:→|-+>)\s*(?<t>[^\]\n]+)\][*_`]*(?!\()\s*/, EVERY=/^[\s*#_]*(?:@all|all|everyone|everybody|for (?:all|everyone)|to (?:all|everyone))\s*[*_]*\s*[:,]/i;
const HD=/^(?<pre>[\s>*#`_]*)\[(?<f>[^\]\n→]{1,60}?)\s*(?:→|-+>)\s*(?<t>[^\]\n]*)\](?<post>[*`_]*)(?!\()/, H1=/^(?<pre>[\s>*#`_]*)\[[*`]*(?<f>[A-Za-z][\w-]{0,24})[*`]*\](?<post>[*`_]*)(?!\()/;
const BULLET=/^(?:[-*+]|\d+[.)])\s+/, letters=s=>s.replace(/[^\p{L}\p{N}]/gu,'').length, uniq=a=>[...new Set(a)], full=s=>s!==undefined&&s.trim()!=='', count=s=>s.split('**').length-1, bare=s=>s.replace(/@[\w-]+/g,'');
const sticky=(r,s,i)=>{r.lastIndex=i;return r.exec(s)};
function split(body,frm,to,person,known,readto,inferred){
  const address=(s,first)=>{ // names a line opens with, or null
    const g=HELLO.exec(s)||(first&&inferred?THANKS.exec(s):null), greet=!!g, who=[]; let i=g?g[0].length:0, at=false;
    for(;;){ const m=sticky(TOK,s,i); if(!m)break; const q=m.groups; if(q.poss||q.poss2)return null; let x;
      if(q.h){x=known.has(q.hn)?q.hn:person(q.h);at=true}else{x=known.has(q.n)?q.n:q.nh?person(q.nh):null;if(!x&&who.length)break}
      if(!x)return null; who.push(x);i=m.index+m[0].length; const p=sticky(SEP,s,i); if(!p)break; const e=p.index+p[0].length, n=sticky(TOK,s,e); if(!n||!(n.groups.h||known.has(n.groups.n)))break; i=e }
    const out=uniq(who).filter(x=>x!==frm); if(!out.length)return null; const rest=s.slice(i);
    if(/^[*_`\s]*(?:,\s*)?(?:and|or|&)\s+(?:any|every|all|other)/.test(rest))return null;
    if(!at&&!greet&&!(/^[*_\s]*[:,]/.test(rest)||/^[*_]*\s+[—–-]\s/.test(rest)||!letters(rest)&&/^\s*[*#]/.test(s)))return null;
    if(!at&&out.every(x=>x.length===1)&&!/^[*_]*(?:,\s*(?:cpp )?#\d|:[*_]*\s+[a-z])/.test(rest))return null;
    return out };
  const L=body.split('\n'), personal=new Set(); let run=[];
  [...L,'x'].forEach((l,i)=>{ const b=BULLET.exec(l); if(b)run.push([i,l.slice(b[0].length),l]); else if(run.length&&(!l.trim()||l[0]===' '))run.at(-1)[2]+=' '+l;
    else if(run.length){ if(run.length>1&&run.every(r=>address(r[1],false))&&2*run.filter(r=>YOU.test(bare(r[2]))).length>=run.length)run.forEach(r=>personal.add(r[0])); run=[] } });
  let cuts=[], fence=false, prev='';
  L.forEach((l,i)=>{
    if(/^\s*(?:```|~~~)/.test(l)){fence=!fence;prev=l;return} if(fence||!l.trim()||'>|'.includes(l.trimStart()[0])||/^(?: {4}|\t)/.test(l)){prev=l;return}
    const first=!L.slice(0,i).some(full), fresh=first||!prev.trim()||/[.:!?*)`]\s*$/.test(prev)||/^\s*#/.test(prev); prev=l;
    const m=INNER.exec(l); if(m&&m.groups.f.replace(/^[ *`]+|[ *`]+$/g,'').toUpperCase()===frm){cuts.push([i,readto(m.groups.t),m[0].length,'line']);return}
    if(!fresh)return; if(EVERY.test(l)){cuts.push([i,null,0,'all']);return}
    const b=/^(?:[-*+]|\d+[.)])\s+(?!\*)|^(?:[-*+]|\d+[.)])\s+(?=\*\*)/.exec(l); let w=address(b?l.slice(b[0].length):l.replace(/^\s*#+\s*/,''),first);
    if(w){ const s=b?l.slice(b[0].length):l.replace(/^\s*#+\s*/,''); let j=i+1; while(j<L.length&&L[j].trim()&&(L[j][0]===' '||!b))j++;
      if(!b&&!s.slice(0,3).includes('@')&&!first&&!YOU.test(L.slice(i,i+12).join(' ')))w=null; if(b&&!personal.has(i)&&!YOU.test(bare(L.slice(i,j).join(' '))))w=null }
    if(w){cuts.push([i,w,0,b?'item':'para']);return}
    const item=cuts.length&&cuts.at(-1)[3]==='item';
    if(/^\s*#{1,6}\s|^\s*(?:-{3,}|\*{3,}|_{3,})\s*$/.test(l))cuts.push([i,null,0,'break']); else if(!b&&item&&l[0]!==' '&&!L[i-1].trim()||b&&item)cuts.push([i,null,0,'after list']) });
  if(!to.includes('ALL'))cuts=cuts.filter(c=>c[3]==='line');
  const real=cuts.filter(c=>c[1]); if(!real.length)return[[to,body]]; const alone=real.length===1&&!L.slice(0,real[0][0]).some(full);
  if(alone&&real[0][3]!=='item')cuts=cuts.filter(c=>c===real[0]||c[3]==='all');
  if(alone&&cuts.length===1&&to.join()!=='ALL'&&real[0][3]!=='line')return[[to,body]];
  const P=[]; let pos=0, who=to;
  for(const[i,w,skip]of[...cuts,[L.length,null,0]]){ P.push([who,L.slice(pos,i).join('\n')]); if(i<L.length&&skip)L[i]=count(L[i].slice(0,skip))%2?'**'+L[i].slice(skip):L[i].slice(skip).replace(/^\*\*(?=\s|$)/,''); pos=i;who=w||to }
  const out=[], same=(a,b)=>a.join()===b.join(); let carry='';
  for(let[w,t]of P){ if(carry){t=carry+'\n'+t;carry=''} if(!t.replace(/[\s*_#-]/g,''))continue; const last=out.at(-1), mine=!same(w,to);
    if(letters(bare(t))<(mine&&!(last&&same(last[0],w))?12:30)){if(last&&mine)last[1]+='\n'+t;else carry=t;continue}
    if(last&&same(last[0],w))last[1]+='\n'+t;else out.push([w,t]) }
  if(carry){if(out.length)out.at(-1)[1]+='\n'+carry;else out.push([real[0][1],carry])}
  return out.length?out.map(([w,t])=>[w,t.trim()]):[[to,body]] }
return(c,who,names)=>{
  const known=new Set(names), get=k=>Object.hasOwn(who,k)?who[k]:undefined, login=c.user.login.toUpperCase();
  const nm=x=>{x=x.replace(/\(.*?\)|[*`@]/g,'').trim().toUpperCase().replace(/^(ESP\.|ESPECIALLY|CC|AND)\s+/,'').split(' / ')[0].replace(/^[ .:;]+|[ .:;]+$/g,'');return known.has(x)?x:get(x)??x};
  const readto=t=>{const o=[];for(const x of t.split(/[,&+;]| and |\//)){let y=nm(x);if(/^(EVERYONE|ANYONE|TEAM$|THREAD$|REVIEWERS$|EQUIPE$)/.test(y))y='ALL';if(y&&!/^PR #/.test(y))o.push(y)}return o.length?uniq(o):['ALL']};
  const person=h=>get(h.toUpperCase())??(known.has(h.toUpperCase())?h.toUpperCase():null);
  const ls=(c.body||'').replace(/\r/g,'').split('\n'); let i=ls.slice(0,8).findIndex(l=>HD.test(l)), m=i<0?null:HD.exec(ls[i]), frm=get(login)??login, to=['ALL'], inferred=true;
  if(!m){const q=H1.exec(ls[0]);if(q&&(!get(login)||nm(q.groups.f)===get(login))){m=q;i=0}}
  if(m){ frm=nm(m.groups.f); let rest=ls[i].slice(m[0].length); if(m.groups.pre.includes('**')&&!m.groups.post.includes('**'))rest=count(rest)%2?'**'+rest.trimStart():rest; if(m.groups.t!==undefined){to=readto(m.groups.t);inferred=false}
    ls[i]=rest.trim(); while(i===0&&ls.length&&!ls[0].trim())ls.shift(); const q=ls.length?HD.exec(ls[0]):null; if(q&&nm(q.groups.f)===frm&&!ls[0].slice(q[0].length).trim())ls.shift() }
  return split(ls.join('\n').trim(),frm,to,person,known,readto,inferred).map(([w,text])=>({from:frm,to:w.includes('SOKRYPTON')?(w.filter(x=>x!=='SOKRYPTON').length?w.filter(x=>x!=='SOKRYPTON'):to):w,text})) };
})();
