-- safe.lua: what a mod's script can reach from inside the match host (asked for tools/beryl/launcher/FOR-OPENDAWNGATE.md). It only looks
S[1]=function()
 for _,n in ipairs{'io','os','package','debug','ffi','require','loadfile','dofile','load','loadstring','setfenv','getfenv'} do p('has %s: %s',n,type(rawget(_G,n))) end
 if type(os)=='table' then local l={} for k in pairs(os) do l[#l+1]=k end p('os: %s',table.concat(l,' ')) end
 if type(io)=='table' then local l={} for k in pairs(io) do l[#l+1]=k end p('io: %s',table.concat(l,' ')) end
 if type(package)=='table' then p('package.loadlib: %s',type(package.loadlib)) end
end
S[2]=function() end
