-- Muzilius, real-game test 2: Sakari's ice block (W) as a SMALL pillar you can SEE for its whole life.
-- Test 1 (2026-12-26): the block stood 30 s, but her ice is only a 4 s effect and the wall is 3.8 m in radius.
-- Runs inside a This PC match, 5 s after entering. Turned on by test_lua in the server's Start-Server.ini (server_flags).
-- Nothing in the game's files changes: all of this is gone when the match ends.
-- The result is in Dawngate-Data/logs/hosts/<match>/dgsim.log: search "muzilius".
-- Distances are metres; the sketch's units = metres x 34.

-- ===== values to play with =====
local PILLAR_SECONDS = 30
local WALL_RADIUS = 1.3      -- Sakari's own is 3.8
local PUSH_RADIUS = 2.5      -- who gets shoved aside when it lands; Sakari's own is 4
local CRYSTAL_SCALE = 1.6    -- the crystal model is about 0.85 m in radius at 1
-- ===============================

local w, h = ability_SnowQueen_W_Forcefield, modifier_SnowQueen_W_Handler
if type(w) ~= 'table' or type(h) ~= 'table' then return 'muzilius: FAILED, no Sakari W script in this match' end
if muzilius_on then return 'muzilius: already on' end
muzilius_on = true

w.lifespan = PILLAR_SECONDS
w.radius = { PUSH_RADIUS }
-- her big ice picture and its mist would hide how small the wall is: a small puff instead
h.forcefieldEffect = nUtil.GetAsset('SnowQueen_passive_crystal_respawn_effect.ServerEventDef')

-- when her script creates the wall: make it small and stand a crystal in it; when it removes the wall, the crystal goes too
local wall, crystal = h.object, nUtil.GetAsset('snowQueen_crystala.Noun')
local create, remove = nObjectManager.CreateObject, nObjectManager.RemoveObjectById
local crystalOf = {}
nObjectManager.CreateObject = function(what, team, pos, turn, scale, ...)
  if what ~= wall then return create(what, team, pos, turn, scale, ...) end
  local id = create(what, team, pos, turn, WALL_RADIUS / 3.8, ...)
  local ok, c = pcall(create, crystal, team, pos, turn, CRYSTAL_SCALE)
  if ok then crystalOf[tostring(id)] = c end
  return id
end
nObjectManager.RemoveObjectById = function(id, ...)
  local c = crystalOf[tostring(id)]
  if c ~= nil then crystalOf[tostring(id)] = nil; pcall(remove, c) end
  return remove(id, ...)
end
return 'muzilius: test 2 on, wall ' .. WALL_RADIUS .. ' m for ' .. PILLAR_SECONDS .. ' s with a crystal in it'
