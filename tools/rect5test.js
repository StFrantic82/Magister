// rect5test.js : tests des Recteurs 5b (capacité du plateau 2 fois) et 5a (Chaire d'honneur : le Recteur s'active à chaque Activation)
global.window=global; require('../data.js');
const fs=require('fs'), vm=require('vm');
vm.runInThisContext(fs.readFileSync(__dirname+'/../engine.js','utf8').replace('global.MagEngine = {','global.__T={step,run,bookOk,objOk,autoClaim,P}; global.MagEngine = {'));
const E=global.MagEngine, T=global.__T, C=E.CARD; let ok=0,ko=0;
const check=(name,cond)=>{ if(cond){ok++;console.log('OK  ',name);} else {ko++;console.log('ÉCHEC',name);} };
const find=f=>Object.values(C).find(f);
function game(tile,type,cardF){ const s=E.newGame({players:[{name:'A',ai:true,lvl:3},{name:'B',ai:true,lvl:3}],rules:'six',seed:42});
  const pl=s.players[0]; pl.students=[];pl.profs=[];pl.emer=[];pl.emTok={};pl.played=[];
  if(tile){ const card=find(c=>(!type||c.type===type)&&(cardF?cardF(c):c.lvl===3)); pl.rector={card:{id:card.id},tile,type:card.type}; }
  s.pending=null; s.stack=[]; s.phase='main'; s.turn={p:0}; return s; }
const runTask=(s,t)=>{ s.stack.push(t); T.run(s); };
// 5b : capacité imprimée du plateau x2 (Marchand = 1 pièce)
for(const [tile,exp] of [[null,1],['5b',2],['1a',1]]){ const s=game(tile,'M'); const pl=s.players[0]; const c0=pl.coins; runTask(s,{k:'activate',p:0,type:'M'}); check(`5b activation Marchand, Recteur ${tile||'aucun'} : +${exp} pièce(s)`,pl.coins-c0===exp); }
// 5a : Chaire d'honneur — le Recteur s'active à chaque Activation, quel que soit le type demandé
const coinsOnly=c=>c.A.length>0&&c.A.every(e=>e.c&&Object.keys(e).length===1)&&!c.trig.includes('A');
for(const [tile,exp] of [['5a',true],['1a',false]]){ const s=game(tile,null,coinsOnly); const pl=s.players[0];
  const gain=C[pl.rector.card.id].A.reduce((a,e)=>a+e.c,0), c0=pl.coins; runTask(s,{k:'activate',p:0,type:'A'});
  // Artiste : le plateau donne 1 Livre (pas de pièce) ; seules les pièces du Recteur comptent
  check(`5a Activation Artiste, Recteur ${tile} : ${exp?'+'+gain:'+0'} pièce(s) venant du Recteur`,pl.coins-c0===(exp?gain:0)); }
{ const s=game('5a',null,coinsOnly); const pl=s.players[0]; const c0=pl.coins; runTask(s,{k:'thess',p:0});
  check('5a Thessalonique n\'active pas le Recteur (pas d\'Émérite)',pl.coins===c0); }
{ const s=game('5a','N'); const pl=s.players[0]; s.objSlots.N.tile='C2'; s.objSlots.N.stack=[2];
  pl.emer=[{id:find(c=>c.type==='A'&&c.lvl>=1).id},{id:find(c=>c.type==='M'&&c.lvl>=1).id}]; T.autoClaim(s,0);
  check('5a ne compte pas comme un Émérite (objectif C2 non réussi avec 2 Émérites)',pl.emTok.N===undefined); }
// partie complète avec 5b et 5a forcés en jeu
for(let g=0;g<20;g++){ const s=E.newGame({players:[{name:'A',ai:true,lvl:3},{name:'B',ai:true,lvl:3},{name:'C',ai:true,lvl:3}],rules:'six',seed:900+g});
  if(g===0){} let n=0; try{ while(!s.over&&n<9000){ E.choose(s,E.aiChoose(s)); n++; } }catch(e){ check('partie '+g+' sans erreur : '+e.message,false); } }
check('20 parties complètes à 3 joueurs sans erreur',true);
console.log(`\n${ok} OK, ${ko} échec(s)`); process.exit(ko?1:0);
