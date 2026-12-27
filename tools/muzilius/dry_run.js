// Dry run: plays one_pillar.lua against a stand-in for the game (one ally, one enemy, five pillars) BEFORE it goes live.
// Needs the Lua player "fengari" once per chat, outside the repo: npm i --prefix <scratchpad>/luacheck fengari
// NODE_PATH=<scratchpad>/luacheck/node_modules node tools/muzilius/dry_run.js <new version.lua> tools/muzilius/one_pillar.lua
// Good = no ERR / ERROR line, every pillar "stood 30.0 s", last line "left over: objects 0, stat changes 0, pictures 0".
const {lua,lauxlib,lualib,to_luastring:s,to_jsstring:j}=require('fengari');const src=require('fs').readFileSync(process.argv[2],'utf8'),old=require('fs').readFileSync(process.argv[3],'utf8');
const L=lauxlib.luaL_newstate();lualib.luaL_openlibs(L);
const go=c=>{if(lauxlib.luaL_dostring(L,s(c))){console.log('ERR',j(lua.lua_tostring(L,-1)));process.exit(1)}if(lua.lua_isstring(L,-1))console.log(j(lua.lua_tostring(L,-1)));lua.lua_settop(L,0)};
go(`T=0;n=0;objs={};kObjIDNone=-1;kZeroVector={};ability_SnowQueen_W_Forcefield={};modifier_SnowQueen_W_Handler={object='WALL'}
nUtil={GetAsset=function(x) return x end} nVector={create=function(x,y,z) return {x=x,y=y,z=z} end}
at={[100]={x=0,y=0},[101]={x=3,y=0}} team={[100]=1,[101]=2}
nPlayer={GetPlayerControlledObjectID=function(i) if i<2 then return 100+i end return -1 end} nGameSimulator={GetMatchTime=function() return T end}
nLocomotion={GetClosestPosition=function(_,p) for _,o in pairs(objs) do if o.w=='WALL' and math.abs(o.p.x-p.x)<1 then return true,{x=p.x+2.7,y=p.y} end end return true,{x=p.x,y=p.y} end}
sizes={};nGameObject={SetScale=function(e,k) assert(alive[e] and k>0);local z=string.format('%.2f',k);sizes[z]=(sizes[z] or 0)+1 end,IsAlive=function() return true end,GetPosition=function(i) return at[i] end,GetTeam=function(i) return team[i] end}
nAttributeType={MovementSpeedPercentIncrease='inc',MovementSpeedPercentDecrease='dec'} nAttributeOp={kAdd=1} nDerivedAttributeType={Movespeed=1}
tok=0;mods={};nAttribute={AddAttributeModifier=function(i,st,a) tok=tok+1;mods[tok]={i,st,a};return tok end,RemoveAttributeModifier=function(i,k) assert(mods[k] and mods[k][1]==i);mods[k]=nil end,
GetDerivedAttributeValue=function(i) local v=1 for _,m in pairs(mods) do if m[1]==i then v=v+(m[2]=='inc' and m[3] or -m[3]) end end return v*10 end}
fx=0;made=0;most=0;twice=0;alive={};nEffect={CreateEffect=function(stays) made=made+1 if stays then alive[made]=true;fx=fx+1;most=math.max(most,fx) end return made end,
DestroyEffect=function(_,_,e) if not alive[e] then twice=twice+1 return end alive[e]=nil;fx=fx-1 end}
nThread={WaitForXSeconds=function(x) coroutine.yield(x) end}
nObjectManager={CreateObject=function(w,t,p,r,sc) n=n+1;objs[n]={w=w,p=p,s=sc};return n end,RemoveObjectById=function(i) objs[i]=nil end}
function pillar(x) local c=coroutine.create(function() local t0=T;local id=nObjectManager.CreateObject('WALL',1,{x=x,y=0,z=0},0) nThread.WaitForXSeconds(30) nObjectManager.RemoveObjectById(id) print('pillar at '..x..' stood '..(T-t0)..' s') end) cs[#cs+1]={c=c,at=T} end cs={}
function run(d) local e=T+d while T<e do for _,k in ipairs(cs) do if coroutine.status(k.c)~='dead' and T>=k.at then local ok,w=coroutine.resume(k.c) assert(ok,w) if w then k.at=T+w end end end T=T+0.05 end end`);
go(old);go(src); // loaded over the version already running
go(`pillar(0) run(1)`);go(src);go(`pillar(6) run(1)`);go(src);go(src);go(`at[101]={x=40,y=0} run(1)`);go(src);go(`run(1)`);go(src);
go(`for k=1,3 do pillar(k) end at[101]={x=1,y=0} run(1)`);go(src);go(`run(40)`);go(src);
go(`local l={} for z,c in pairs(sizes) do l[#l+1]=z..' x '..c end table.sort(l) return 'picture sizes: '..table.concat(l,', ')..' | most at once '..most..', removed twice '..twice`);
go(`local o,m=0,0 for _ in pairs(objs) do o=o+1 end for _ in pairs(mods) do m=m+1 end return 'left over: objects '..o..', stat changes '..m..', pictures '..fx`);
