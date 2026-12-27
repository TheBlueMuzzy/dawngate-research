-- Muzilius, real-game test 4: Sakari's ice block (W) as a 2.25 m pillar that checks its own wall.
-- Test 1: her own 3.8 m stood 30 s and blocked. Test 2: 1.3 m = no wall. Test 3: 2.7 m = a wall, 2.1 m = no wall.
-- Why small walls vanish (read in the game's code): it takes a body size off the wall's radius and drops the wall
-- if 1 m or less is left. Test 4 (2026-12-26): 2.25, 2.4 and 2.55 m = no wall, 2.7 m = a wall.
-- So: after each pillar lands the script asks the game "can you stand in the middle of it?". If yes, there is no wall:
-- that pillar gets the next wall size in WALL_RADII, and so do all later ones. The crystal always stays CRYSTAL_SHOWN wide.
-- Runs inside a This PC match, every 2 s from 5 s after entering, so an edit here should reach a running match (unproven).
-- So it must be safe to run many times: what has to survive between runs is kept in muzilius_state.
-- Turned on by test_lua=5-7200/2:<this file> in the server's Start-Server.ini (server_flags).
-- Nothing in the game's files changes: all of this is gone when the match ends.
-- The result is in Dawngate-Data/logs/hosts/<match>/dgsim.log: search "muzilius".
-- Distances are metres; the sketch's units = metres x 34.

-- ===== values to play with =====
local PILLAR_SECONDS = 30
local CRYSTAL_SHOWN = 2.25                    -- how wide the pillar looks (radius)
local WALL_RADII = { 2.7 }                    -- 2.55 and less = no wall (test 4). Several = first choice, then fall-backs
local PUSH_RADIUS = 4        -- who gets shoved aside when it lands; Sakari's own, so nobody ends up inside a wall
-- ===============================
local OWN_WALL_RADIUS = 3.8  -- Sakari's wall at scale 1
local CRYSTAL_RADIUS = 0.85  -- the crystal model at scale 1, about
local CHECK_AFTER = 1        -- seconds a wall gets to settle before it is checked

local w, h = ability_SnowQueen_W_Forcefield, modifier_SnowQueen_W_Handler
if type(w) ~= 'table' or type(h) ~= 'table' then return 'muzilius: FAILED, no Sakari W script in this match' end

-- kept between runs: the game's own functions (never our wrapped ones), the standing pillars, loaded pictures
muzilius_state = muzilius_state or {
  create = nObjectManager.CreateObject, remove = nObjectManager.RemoveObjectById,
  pillars = {}, assets = {}, notes = {}, made = 0,
}
local M = muzilius_state
-- other sizes than last run = start the search for a working wall again
local sizes = table.concat(WALL_RADII, ' > ')
if M.sizes ~= sizes then M.sizes, M.try, M.checkWorks = sizes, 1, true end

local function asset(name)
  if M.assets[name] == nil then M.assets[name] = nUtil.GetAsset(name) end
  return M.assets[name]
end
local function note(text) M.notes[#M.notes + 1] = text end
local function now() return nGameSimulator.GetMatchTime() end

-- can a shaper stand here? true / false, or nil when the game can't say
local function walkable(pos)
  local ok, answer = pcall(function()
    local found, near = nLocomotion.GetClosestPosition(nPlayer.GetPlayerControlledObjectID(0), nVector.create(pos.x, pos.y, 0))
    if not found or near == nil then return nil end
    local dx, dy = near.x - pos.x, near.y - pos.y
    M.gap = math.sqrt(dx * dx + dy * dy)
    return M.gap < 0.3
  end)
  if ok then return answer end
  return nil
end

w.lifespan = PILLAR_SECONDS
w.radius = { PUSH_RADIUS }
-- her big ice picture and its mist would hide how small the wall is: a small puff instead
h.forcefieldEffect = asset('SnowQueen_passive_crystal_respawn_effect.ServerEventDef')

local wall, crystal = h.object, asset('snowQueen_crystala.Noun')

-- look at every pillar whose newest wall hasn't been checked yet
local function checkWalls()
  for _, p in pairs(M.pillars) do
    if M.checkWorks and not p.done and now() - p.since >= CHECK_AFTER then
      local open = walkable(p.pos)
      local size = WALL_RADII[p.try]
      if not p.wasOpen or open == nil then
        p.done = true
        note('pillar ' .. p.number .. ': ' .. size .. ' m, could not be checked here')
      elseif not open then
        p.done = true
        note('pillar ' .. p.number .. ': ' .. size .. ' m, WALL OK, nearest you can stand to its middle: ' .. string.format('%.2f', M.gap or -1) .. ' m')
      elseif WALL_RADII[p.try + 1] then
        note('pillar ' .. p.number .. ': ' .. size .. ' m, NO WALL, trying ' .. WALL_RADII[p.try + 1] .. ' m')
        p.try, p.since = p.try + 1, now()
        M.try = math.max(M.try, p.try)
        local ok, extra = pcall(M.create, wall, p.team, p.pos, p.turn, WALL_RADII[p.try] / OWN_WALL_RADIUS)
        if ok then p.extras[#p.extras + 1] = extra end
      else
        -- even the size that is known to block looks open: then it's the check that is wrong, not the walls
        M.checkWorks, M.try = false, 1
        note('the check says NO WALL even at ' .. size .. ' m: the check can not be trusted, turned off')
      end
    end
  end
end

-- when her script creates the wall: make it our size and stand a crystal in it; when it removes the wall, the rest goes too
nObjectManager.CreateObject = function(what, team, pos, turn, scale, ...)
  if what ~= wall then return M.create(what, team, pos, turn, scale, ...) end
  pcall(checkWalls)
  local wasOpen = walkable(pos)
  local id = M.create(what, team, pos, turn, WALL_RADII[M.try] / OWN_WALL_RADIUS, ...)
  M.made = M.made + 1
  local p = { number = M.made, team = team, pos = pos, turn = turn, try = M.try, wasOpen = wasOpen, since = now(), extras = {} }
  local ok, c = pcall(M.create, crystal, team, pos, turn, CRYSTAL_SHOWN / CRYSTAL_RADIUS)
  if ok then p.extras[1] = c end
  M.pillars[tostring(id)] = p
  return id
end
nObjectManager.RemoveObjectById = function(id, ...)
  local p = M.pillars[tostring(id)]
  if p then
    M.pillars[tostring(id)] = nil
    for _, extra in ipairs(p.extras) do pcall(M.remove, extra) end
  end
  return M.remove(id, ...)
end

local ok, err = pcall(checkWalls)
if not ok then note('check ERROR ' .. tostring(err)) end
local report = 'muzilius: test 5 on, looks ' .. CRYSTAL_SHOWN .. ' m, wall now ' .. WALL_RADII[M.try] .. ' m, pillars so far ' .. M.made
for _, text in ipairs(M.notes) do report = report .. '\nmuzilius: ' .. text end
M.notes = {}
return report
