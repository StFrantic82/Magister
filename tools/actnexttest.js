global.window=global;const R=f=>require(require('path').join(__dirname,'..',f));R('data.js');R('i18n.js');R('i18n2.js');R('engine.js');const E=MagEngine;
const S=E.newGame({players:[{name:'Moi'},{name:'IA',ai:true}],rules:'six',seed:7});
let g=0; while(!(S.phase==='main'&&S.pending&&S.pending.kind==='turn'&&S.pending.p===0)&&g++<200) E.choose(S,E.aiChoose(S));
const pl=S.players[0];
// X : Professeur Artiste dont la capacité permet une promotion ; Y : Étudiant Artiste (capacité +5 pièces)
const X=Object.keys(E.CARD).map(Number).find(i=>E.CARD[i].trig.includes('A')&&i>16), Y=Object.keys(E.CARD).map(Number).find(i=>E.CARD[i].trig.includes('A')&&i>16&&i!==X);
E.CARD[X].A=[{p:1}]; E.CARD[Y].A=[{c:5}];
pl.profs=[{id:X}]; pl.students=[{id:Y}]; pl.coins=20; pl.infl=20; pl.emer=[];
// carte de la rangée qui active Artiste
const slot=S.row.findIndex(c=>c!=null); const Z=Object.keys(E.CARD).map(Number).find(i=>E.CARD[i].act==='A'&&!S.row.includes(i)&&i!==X&&i!==Y); E.CARD[Z].H=[]; S.row[slot]=Z;
const pick=(f,label)=>{ const k=S.pending.opts.findIndex(f); if(k<0){console.log('NO OPT',label,S.pending.kind,S.pending.opts.map(o=>o.label));process.exit(1)} E.choose(S,k); };
pick(o=>o.hire===slot||(o.cards||[]).includes(Z),'hire');
let guard=0;
while(S.pending&&S.pending.p===0&&guard++<20){
  const pd=S.pending;
  if(pd.kind==='choice') pick(o=>o.act==='A','act');
  else if(pd.opts.some(o=>(o.cards||[]).includes(Y)&&o.to==='S')) pick(o=>(o.cards||[]).includes(Y)&&o.to==='S','promoY');
  else if(pd.kind==='turn'||pd.kind==='end') break;
  else { console.log('pending',pd.kind,JSON.stringify(pd.opts.map(o=>Object.assign({},o,{label:undefined})))); break; }
}
console.log('profs',pl.profs.map(c=>E.CARD[c.id].name),'coins',pl.coins);
console.log(S.log.slice(-8).map(l=>typeof l==='string'?l:JSON.stringify(l)).join('\n'));
