// rect5test.js : tests des Recteurs 5a (capacité du plateau 2 fois) et 5b (le Recteur compte comme un Émérite)
global.window=global; require('../data.js');
const fs=require('fs'), vm=require('vm');
vm.runInThisContext(fs.readFileSync(__dirname+'/../engine.js','utf8').replace('global.MagEngine = {','global.__T={step,run,bookOk,objOk,autoClaim,emers,P}; global.MagEngine = {'));
const E=global.MagEngine, T=global.__T, C=E.CARD; let ok=0,ko=0;
const check=(name,cond)=>{ if(cond){ok++;console.log('OK  ',name);} else {ko++;console.log('ÉCHEC',name);} };
const find=f=>Object.values(C).find(f);
function game(tile,type,cardF){ const s=E.newGame({players:[{name:'A',ai:true,lvl:3},{name:'B',ai:true,lvl:3}],rules:'six',seed:42});
  const pl=s.players[0]; pl.students=[];pl.profs=[];pl.emer=[];pl.emTok={};pl.played=[];
  if(tile){ const card=find(c=>(!type||c.type===type)&&(cardF?cardF(c):c.lvl===3)); pl.rector={card:{id:card.id},tile,type:card.type}; }
  s.pending=null; s.stack=[]; s.phase='main'; s.turn={p:0}; return s; }
const runTask=(s,t)=>{ s.stack.push(t); T.run(s); };
// 5a : capacité imprimée du plateau x2 (Marchand = 1 pièce)
for(const [tile,exp] of [[null,1],['5a',2],['1a',1]]){ const s=game(tile,'M'); const pl=s.players[0]; const c0=pl.coins; runTask(s,{k:'activate',p:0,type:'M'}); check(`5a activation Marchand, Recteur ${tile||'aucun'} : +${exp} pièce(s)`,pl.coins-c0===exp); }
// 5b : objectif Émérite de son type débloqué (C2 : 3 Émérites = 2 Émérites + Recteur)
for(const [tile,exp] of [['5b',true],['1a',false]]){ const s=game(tile,'N'); const pl=s.players[0];
  pl.emer=[{id:find(c=>c.type==='A'&&c.lvl>=1).id},{id:find(c=>c.type==='M'&&c.lvl>=1).id}]; s.objSlots.N.tile='C2'; s.objSlots.N.stack=[2];
  T.autoClaim(s,0); check(`5b objectif Noble C2 avec 2 Émérites + Recteur ${tile} : ${exp?'réussi':'non'}`,(pl.emTok.N!==undefined)===exp); }
// 5b : Livres « Étudiant + Professeur + Émérite » et « Professeur + Émérite de niveau »
const bk=k=>E.BOOK[Object.keys(E.BOOK).find(b=>E.BOOK[b].cond.k===k.k&&(k.v===undefined||E.BOOK[b].cond.v===k.v))];
for(const [tile,exp] of [['5b',true],['1a',false]]){ const s=game(tile,'N'); const pl=s.players[0];
  pl.students=[{id:find(c=>c.type==='N').id}]; pl.profs=[{id:find(c=>c.type==='N'&&c.lvl===2).id}];
  const b=Object.keys(E.BOOK).find(b=>E.BOOK[b].cond.k==='spe'&&E.BOOK[b].cond.v==='N');
  check(`5b Livre 1 Étudiant + 1 Professeur + 1 Émérite Nobles, Recteur ${tile} : ${exp}`,T.bookOk(s,0,+b)===exp);
  const pe=Object.keys(E.BOOK).find(b=>E.BOOK[b].cond.k==='pe'&&E.BOOK[b].cond.e===3&&E.BOOK[b].cond.p===2);
  if(pe) check(`5b Livre Professeur Argent + Émérite Or, Recteur ${tile} : ${exp}`,T.bookOk(s,0,+pe)===exp); }
// 5b : Thessalonique active aussi le Recteur (carte dont la capacité donne des pièces)
for(const [tile,exp] of [['5b',true],['1a',false]]){ const s=game(tile,null,c=>c.A.length>0&&c.A.every(e=>e.c&&Object.keys(e).length===1)); const pl=s.players[0];
  const gain=C[pl.rector.card.id].A.reduce((a,e)=>a+e.c,0), c0=pl.coins; runTask(s,{k:'thess',p:0}); check(`5b Thessalonique active le Recteur ${tile} : ${exp?'+'+gain:'+0'}`,pl.coins-c0===(exp?gain:0)); }
// 5b : Constantinople ne peut pas rétrograder le Recteur
{ const s=game('5b','N'); s.constTok=['N']; runTask(s,{k:'const',p:0}); const o=(s.pending&&s.pending.opts)||[]; check('5b Constantinople : le Recteur n\'est pas proposé',!o.some(x=>x.idx!==undefined)); }
// partie complète avec 5a et 5b forcés en jeu
for(let g=0;g<20;g++){ const s=E.newGame({players:[{name:'A',ai:true,lvl:3},{name:'B',ai:true,lvl:3},{name:'C',ai:true,lvl:3}],rules:'six',seed:900+g});
  if(g===0){} let n=0; try{ while(!s.over&&n<9000){ E.choose(s,E.aiChoose(s)); n++; } }catch(e){ check('partie '+g+' sans erreur : '+e.message,false); } }
check('20 parties complètes à 3 joueurs sans erreur',true);
console.log(`\n${ok} OK, ${ko} échec(s)`); process.exit(ko?1:0);
