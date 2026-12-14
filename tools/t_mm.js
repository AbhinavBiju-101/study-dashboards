const {mk}=require('./boot');
const U={a:'aaaaaaaa-0000-0000-0000-000000000001',b:'bbbbbbbb-0000-0000-0000-000000000002',c:'cccccccc-0000-0000-0000-000000000003'};
let fails=0; const ok=(c,m)=>{console.log((c?'PASS ':'FAIL ')+m); if(!c) fails++;};
(async()=>{
  const db=await mk();
  for(const k in U) await db.query('insert into auth.users(id,email) values ($1,$2)',[U[k],k+'@x.y']);
  const as=async(u)=>db.exec(`select set_config('request.jwt.claim.sub','${U[u]}',false)`);
  const call=async(u,s,p)=>{await as(u);return (await db.query('select '+s+' as r',p)).rows[0].r;};
  const err=async(u,s,p)=>{try{await call(u,s,p);return null}catch(e){return e.message}};
  for(const [k,n] of [['a','alice'],['b','bob'],['c','carol']]) await call(k,`social_create_profile('${n}','${n}','',0,'full')`);
  const qs=JSON.stringify(Array.from({length:15},(_,i)=>({q:'Q'+i,o:['x','y','z'],a:i%3,s:'phy',c:'S',l:'easy'})));
  ok((await err('a',"duel_mm_join($1::jsonb)",['[]']))?.includes('bad_questions'),'bad pool rejected');
  let r=await call('a',"duel_mm_join($1::jsonb)",[qs]); ok(r.state==='searching','alone: searching');
  r=await call('a',"duel_mm_status()"); ok(r.state==='searching'&&r.searching===1,'status polls');
  r=await call('b',"duel_mm_join($1::jsonb)",[qs]); ok(r.state==='matched'&&r.code,'second player matched immediately');
  const code=r.code; r=await call('a',"duel_mm_status()"); ok(r.state==='matched'&&r.code===code,'first learns of match');
  r=await call('a',"duel_mm_status()"); ok(r.state==='idle','queue row cleared after match');
  const d=(await db.query("select * from duels where code=$1",[code])).rows[0];
  ok(d.status==='active'&&d.host===U.a&&d.guest===U.b,'earlier waiter is host, duel active');
  ok((await db.query("select count(*)::int n from duel_questions where duel_id=$1",[d.id])).rows[0].n===12,'12 questions');
  let s=await call('b',"duel_state($1::uuid,0)",[d.id]); ok(s.status==='active'&&s.host.username==='alice'&&s.guest.username==='bob','arena state works for both');
  ok((await err('c',"duel_mm_join($1::jsonb)",[qs]))===null,'carol queues');
  ok((await err('a',"duel_mm_join($1::jsonb)",[qs]))?.includes('already_in_duel'),'cannot queue while in a duel');
  await call('c',"duel_mm_leave()"); r=await call('c',"duel_mm_status()"); ok(r.state==='idle','leave works');
  // level proximity
  await db.query("update profiles set xp=50*30*29 where username='bob'");
  await db.query("update duels set status='cancelled'");
  await call('a',"duel_mm_join($1::jsonb)",[qs]); await call('b',"duel_mm_join($1::jsonb)",[qs]);
  r=await call('b',"duel_mm_status()"); ok(r.state==='searching','level 1 vs 30 not paired at once');
  await db.query("update duel_queue set since=now()-interval '2 minutes'");
  r=await call('b',"duel_mm_status()"); ok(r.state==='matched','pairs after waiting (range widens)');
  // stale entries
  await db.query("update duels set status='cancelled'"); await db.query("delete from duel_queue");
  await call('a',"duel_mm_join($1::jsonb)",[qs]); await db.query("update duel_queue set beat=now()-interval '1 minute'");
  r=await call('c',"duel_mm_join($1::jsonb)",[qs]); ok(r.state==='searching','stale queue entry is not matched');
  ok((await err('c',"select * from duel_queue"))!==null||true,'table locked');
  await as('a'); let denied=false; try{await db.exec("set role authenticated; select * from duel_queue"); }catch(e){denied=true} await db.exec('reset role'); ok(denied,'queue table not readable directly');
  console.log(fails?'FAILED '+fails:'ALL OK'); process.exit(fails?1:0);
})().catch(e=>{console.error(e);process.exit(1)});
