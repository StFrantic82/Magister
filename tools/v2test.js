// v2test.js : Version 2 (Professeur 4 pièces, Émérite 8 pièces, Recteur 8 influence)
global.window=global; require('../data.js'); require('../engine.js');
const E=global.MagEngine; let ok=0,ko=0; const check=(n,c)=>{c?ok++:ko++;console.log(c?'OK  ':'ÉCHEC',n);};
for(const [rules,pc,ec,rc] of [['six',3,6,6],['v2',4,8,8]]){
  const r=E.rulesOf(E.newGame({players:[{name:'A',ai:true},{name:'B',ai:true}],rules,seed:1}));
  check(`${rules} : coûts ${r.pcost||3}/${r.ecost||6}/${r.rcost} attendus ${pc}/${ec}/${rc}`,(r.pcost||3)===pc&&(r.ecost||6)===ec&&r.rcost===rc);
  // parties rapides : on vérifie le coût réellement payé à chaque promotion
  let bad=0,seen={S:0,E:0,R:0},turns=0; const N=25;
  for(let g=0;g<N;g++){ const s=E.newGame({players:[{name:'A',ai:true,lvl:1},{name:'B',ai:true,lvl:1}],rules,seed:g*7919+3}); let n=0;
    while(!s.over&&n<5000){ const k=E.fastChoose(s), o=s.pending&&s.pending.opts&&s.pending.opts[k];
      const p=s.pending&&s.pending.p, pl=p!=null&&s.players[p], c0=pl&&pl.coins, i0=pl&&pl.infl, red=pl&&pl.rector&&pl.rector.tile==='4a'?2:0;
      if(o&&o.to&&o.label&&!red){ seen[o.to]++; const a=o.label.a;
        if(o.to==='S'&&a[1]!==pc) bad++; if(o.to==='E'&&a[1]!==ec) bad++; if(o.to==='R'&&a[1]!==rc) bad++; }
      E.choose(s,k); n++; }
    turns+=s.turnNo/2; }
  console.log(`   ${rules} : promotions vues S=${seen.S} E=${seen.E} R=${seen.R}, ${(turns/N).toFixed(1)} tours/joueur en moyenne`);
  check(`${rules} : toutes les promotions proposées au bon coût`,bad===0);
}
console.log(`${ok} OK, ${ko} échec(s)`);
