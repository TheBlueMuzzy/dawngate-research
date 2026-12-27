-- Muzilius, real-game test 3: how SMALL can Sakari's ice block (W) get and still be a wall?
-- Test 1: her own size (3.8 m) stood 30 s and blocked. Test 2: 1.3 m stood 30 s with a crystal, but he walked through it
-- (the game refuses a very small wall: "very small dynamic obstacle" in the log).
-- Now each W is the next size in WALL_SCALES, then it starts over. The crystal is drawn as wide as the wall should be.
-- Runs inside a This PC match, every 5 s from 5 s after entering, so an edit here should reach a running match (unproven).
-- So it must be safe to run many times: what has to survive between runs is kept in muzilius_state.
-- Turned on by test_lua=5-7200/5:<this file> in the server's Start-Server.ini (server_flags).
-- Nothing in the game's files changes: all of this is gone when the match ends.
-- The result is in Dawngate-Data/logs/hosts/<match>/dgsim.log: search "muzilius" and "very small dynamic".
-- That warning is written only 3 times per match, so only the FIRST round of sizes can be read from the log.
-- Distances are metres; the sketch's units = metres x 34.

-- ===== values to play with =====
local PILLAR_SECONDS = 30
local WALL_SCALES = { 1.0, 0.7, 0.55, 0.42 }  -- x 3.8 m = 3.8, 2.7, 2.1, 1.6 m in radius
local PUSH_RADIUS = 4        -- who gets shoved aside when it lands; Sakari's own, so nobody ends up inside a wall
-- ===============================
local OWN_WALL_RADIUS = 3.8  -- Sakari's wall at scale 1
local CRYSTAL_RADIUS = 0.85  -- the crystal model at scale 1, about

local w, h = ability_SnowQueen_W_Forcefield, modifier_SnowQueen_W_Handler
if type(w) ~= 'table' or type(h) ~= 'table' then return 'muzilius: FAILED, no Sakari W script in this match' end
-- kept between runs: the game's own functions (never our wrapped ones), the standing crystals, the count, loaded pictures
muzilius_state = muzilius_state or {
  create = nObjectManager.CreateObject, remove = nObjectManager.RemoveObjectById,
  crystalOf = {}, casts = 0, assets = {},
}
local M = muzilius_state
local function asset(name)
  if M.assets[name] == nil then M.assets[name] = nUtil.GetAsset(name) end
  return M.assets[name]
end

w.lifespan = PILLAR_SECONDS
w.radius = { PUSH_RADIUS }
-- her big ice picture and its mist would hide how small the wall is: a small puff instead
h.forcefieldEffect = asset('SnowQueen_passive_crystal_respawn_effect.ServerEventDef')

-- when her script creates the wall: give it the next size and stand a crystal in it; when it removes the wall, the crystal goes too
local wall, crystal = h.object, asset('snowQueen_crystala.Noun')
local create, remove, crystalOf = M.create, M.remove, M.crystalOf
nObjectManager.CreateObject = function(what, team, pos, turn, scale, ...)
  if what ~= wall then return create(what, team, pos, turn, scale, ...) end
  local size = WALL_SCALES[M.casts % #WALL_SCALES + 1]
  M.casts = M.casts + 1
  local id = create(what, team, pos, turn, size, ...)
  local ok, c = pcall(create, crystal, team, pos, turn, size * OWN_WALL_RADIUS / CRYSTAL_RADIUS)
  if ok then crystalOf[tostring(id)] = c end
  return id
end
nObjectManager.RemoveObjectById = function(id, ...)
  local c = crystalOf[tostring(id)]
  if c ~= nil then crystalOf[tostring(id)] = nil; pcall(remove, c) end
  return remove(id, ...)
end
return 'muzilius: test 3 on, wall scales ' .. table.concat(WALL_SCALES, ' > ') .. ', one per W, ' .. PILLAR_SECONDS .. ' s each'
