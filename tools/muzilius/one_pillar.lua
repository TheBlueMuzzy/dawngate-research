-- Muzilius, real-game test 1: does Sakari's ice block (W) stand 30 s instead of 4?
-- Runs inside a This PC match, 5 s after entering. Turned on by test_lua in the server's Start-Server.ini (server_flags).
-- Nothing in the game's files changes: the value goes back to 4 when the match ends. Needs Sakari, any side.
-- The result is in Dawngate-Data/logs/hosts/<match>/dgsim.log: search "muzilius".
local PILLAR_SECONDS = 30

local w = ability_SnowQueen_W_Forcefield
if type(w) ~= 'table' then return 'muzilius: FAILED, no Sakari W script in this match' end
local before = w.lifespan
w.lifespan = PILLAR_SECONDS
return 'muzilius: ice block ' .. tostring(before) .. ' s -> ' .. tostring(w.lifespan) .. ' s'
