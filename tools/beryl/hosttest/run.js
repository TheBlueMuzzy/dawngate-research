// plays a match in the test host without any player: node run.js <seconds> <probe.lua>
const net=require('net'),fs=require('fs'),cp=require('child_process'),path=require('path');
const secs=+process.argv[2],probe=process.argv[3],DEV=fs.existsSync('B:/Dawngate/Beryl-Dev/game')?'B:/Dawngate/Beryl-Dev':'C:/Games/Beryl-Dev',G=DEV+'/testhost/Dawngate/game',out=path.join(__dirname,'hostrun');
fs.mkdirSync(out,{recursive:true});fs.writeFileSync(G+'/dgsim_start.lua','return "start"');fs.copyFileSync(probe,G+'/dgsim_probe.lua');
let ini=fs.readFileSync(G+'/dgsim.ini','utf8').replace(/^probe_ms=.*$/m,'probe_ms='+(process.env.PROBE||250));fs.writeFileSync(G+'/dgsim.ini',ini);
let child;const say=(...a)=>console.log(...a);
const srv=net.createServer(c=>{let b='';c.on('error',()=>{});c.on('data',d=>{b+=d;let i;while((i=b.indexOf('\n'))>=0){const l=b.slice(0,i);b=b.slice(i+1);const m=JSON.parse(l);
 if(m.t==='hello'){say('hello',m.build);c.write(JSON.stringify({t:'createGame',gameId:1,level:'SM_Map_v5',mode:'practice',seed:7919,descriptors:1036,roster:[]})+"\n")}
 else if(m.t!=='reportGMSUpdate')say('host:',l.slice(0,200))}})});
srv.listen(10940,'127.0.0.1',()=>{child=cp.spawn(G+'/Dawngate.exe',(process.env.ARGS||'').split(' ').filter(Boolean),{cwd:G,stdio:'ignore',env:{...process.env,DGGMS_CONTROL:'127.0.0.1:10940',DGGMS_MATCH:'1',DGGMS_TOKEN:'t',DGGMS_BIND:'127.0.0.1:10942',DGGMS_DATA:out.replace(/\//g,'\\'),DGGMS_OPTIONS:'lua_probes=1;bots=0;shaper_select=0;fog=0;watchdog_s=0;load_timeout_ms=600000;hello_timeout_ms=600000;ability_request_log_limit=400;'+(process.env.OPTS||'')}});
 say('pid',child.pid);child.on('exit',x=>{say('host exit',x);process.exit()});setTimeout(()=>child.kill(),secs*1000);setInterval(()=>{try{if(fs.readFileSync(out+"/dgsim.log","latin1").includes("ALLDONE"))child.kill()}catch(e){}},1000)});
