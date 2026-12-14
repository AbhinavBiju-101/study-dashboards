const {mk}=require('./boot');
const U={a:'aaaaaaaa-0000-0000-0000-000000000001',b:'bbbbbbbb-0000-0000-0000-000000000002',c:'cccccccc-0000-0000-0000-000000000003',d:'dddddddd-0000-0000-0000-000000000004'};
let fails=0; const ok=(c,m)=>{console.log((c?'PASS ':'FAIL ')+m); if(!c) fails++;};
(async()=>{
  const db=await mk();
  for(const k in U) await db.query('insert into auth.users(id,email) values ($1,$2)',[U[k],k+'@x.y']);
  const as=async(u)=>db.exec(`select set_config('request.jwt.claim.sub','${U[u]}',false)`);
  const call=async(u,s,p)=>{await as(u);return (await db.query('select '+s+' as r',p)).rows[0].r;};
  const err=async(u,s,p)=>{try{await call(u,s,p);return null}catch(e){return e.message}};
  const names={a:'alice',b:'bob',c:'carol',d:'dave'};
  for(const k in names) await call(k,`social_create_profile('${names[k]}','${names[k]}','',0,'full')`);
  for(const x of ['b','c']){ await call('a',`social_request('${names[x]}')`); await call(x,"social_respond('alice',true)"); }
  ok((await err('a',"group_create('Study',array['dave'])"))?.includes('not_friends'),'only friends can be added');
  ok((await err('a',"group_create('',array['bob'])"))?.includes('bad_name'),'name required');
  let g=await call('a',"group_create('Phy crew',array['bob','carol'])"); const id=g.id; ok(id>0,'group created');
  let info=await call('b',"group_info($1)",[id]); ok(info.members.length===3&&info.name==='Phy crew'&&!info.owner,'member sees 3 members, not owner');
  ok(info.members.find(m=>m.username==='carol').friend===false,'bob is not friends with carol (flag)');
  ok((await err('d',"group_info($1)",[id]))?.includes('group_not_found'),'non-member cannot read info');
  ok((await err('d',"group_thread($1)",[id]))?.includes('group_not_found'),'non-member cannot read thread');
  ok((await err('d',"group_send($1,'hi')",[id]))?.includes('group_not_found'),'non-member cannot send');
  let m=await call('b',"group_send($1,'hello all')",[id]); ok(m.mine&&m.from.username==='bob','bob sent');
  let inb=await call('a',"group_inbox()"); ok(inb.length===1&&inb[0].unread===1&&inb[0].last_body==='hello all'&&inb[0].members===3,'alice inbox unread=1');
  inb=await call('b',"group_inbox()"); ok(inb[0].unread===0,'sender has no unread');
  await call('a',"group_mark_read($1)",[id]); inb=await call('a',"group_inbox()"); ok(inb[0].unread===0,'mark read');
  let th=await call('c',"group_thread($1)",[id]); ok(th.length===2&&th[0].kind==='sys'&&th[1].body==='hello all'&&!th[1].mine&&th[1].from.display_name==='bob','thread has sys + msg with sender');
  ok(await call('c',"group_react($1,'👍')",[m.id])===true,'react'); th=await call('a',"group_thread($1)",[id]); ok(th[1].reactions[0].n===1&&th[1].reactions[0].mine===false,'reaction visible');
  ok(await call('c',"group_react($1,'👍')",[m.id])===false,'toggle off');
  ok((await err('c',"group_react($1,'a')",[m.id]))?.includes('bad_emoji'),'bad emoji');
  ok(await call('c',"group_edit_msg($1,'x')",[m.id])===false,'cannot edit others');
  ok(await call('b',"group_edit_msg($1,'hello, all')",[m.id])===true,'edit own'); th=await call('a',"group_thread($1)",[id]); ok(th[1].edited&&th[1].body==='hello, all','edited shown');
  ok(await call('c',"group_delete_msg($1)",[m.id])===false,'cannot delete others');
  await call('a',"social_request('dave')"); await call('d',"social_respond('alice',true)"); await call('b',"social_request('dave')"); await call('d',"social_respond('bob',true)");
  await call('a',"group_add($1,array['dave'])",[id]);
  ok((await err('a',"group_add($1,array['dave'])",[id]))===null,'adding twice is harmless');
  ok((await err('b',"group_add($1,array['dave'])",[id]))===null,'ok'); 
  ok((await err('c',"group_remove($1,'bob')",[id]))?.includes('not_owner'),'only owner removes');
  await call('a',"group_remove($1,'dave')",[id]); ok((await err('d',"group_thread($1)",[id]))?.includes('group_not_found'),'removed member loses access');
  // attachments
  await call('b',"group_send($1,'',$2::jsonb)",[id,JSON.stringify({path:U.b+'/f.png',name:'f.png',type:'image/png',size:10})]);
  await as('c'); ok((await db.query("select chat_can_read($1) r",[U.b+'/f.png'])).rows[0].r===true,'member can read group file');
  await as('d'); ok((await db.query("select chat_can_read($1) r",[U.b+'/f.png'])).rows[0].r===false,'non-member cannot');
  ok((await err('c',"group_send($1,'',$2::jsonb)",[id,JSON.stringify({path:U.b+'/f.png'})]))?.includes('bad_attachment'),'cannot attach others files');
  await call('a',"group_rename($1,'Physics')",[id]); ok((await call('b',"group_info($1)",[id])).name==='Physics','rename');
  // owner leaves -> ownership passes
  await call('a',"group_leave($1)",[id]); info=await call('b',"group_info($1)",[id]); ok(info.members.length===2&&info.members.some(x=>x.owner),'owner transfers on leave');
  await call('b',"group_leave($1)",[id]); await call('c',"group_leave($1)",[id]);
  ok((await db.query("select count(*)::int n from chat_groups")).rows[0].n===0,'empty group deleted');
  console.log(fails?'FAILED '+fails:'ALL OK'); process.exit(fails?1:0);
})().catch(e=>{console.error(e);process.exit(1)});
