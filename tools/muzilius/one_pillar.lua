-- Muzilius in the real game: Sakari's ice block (W) as his pillar, crystal 2.25 m (DECIDED), 2.7 m wall, with the Speed aura (test 6).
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
-- the Speed aura (W's B), numbers of rank 5; every pillar you stand near adds its own
local AURA_RADIUS = 7           -- same as the circle of Desecrator's ultimate, so you see exactly where it works (the sketch has 7.35 = 250 units)
local ALLY_SPEED = 0.15        -- allies (him too): +15% movement per pillar
local ENEMY_SLOW = 0.20        -- enemies: -20% movement per pillar
local SLOW_LIMIT = 0.60        -- all pillars together never slow more than this
local AURA_STAYS = 1.5         -- seconds it lasts after leaving the circle
-- the circle on the ground, borrowed from another shaper (all names: tools/muzilius/fx_all.js).
-- The one that works (test 11): desecrator_default_ult_zombie_AOE_effect, his ultimate, mist + blue range circle. Its RING_SECONDS was 7.5. His E = desecrator_default_DG_effect
-- (radius 6 m). Ground circles are placed on a SPOT, not hung on an object: hung on one they don't show.
-- Played again every RING_SECONDS (his ultimate's own mist lasts about 8). Several names = shown one after the other.
-- Test 12: area effects of other shapers, six per pillar, 5 s each from landing. Change BATCH to see the next six.
local BATCH = 1
local BATCHES = {
  { 'dreamer_nightmare_AOE_effect', 'bloodmage_default_W_AOE_effect', 'druid_default_E_ground_effect',
    'SnowQueen_R_SlowZone', 'loremaster_E_AOE_effect', 'desecrator_default_DG_effect' },
  { 'salous_default_spirit_orb_aoe_effect', 'planeswalker_default_E_aoe_effect', 'raider_default_Q_aoe_effect',
    'dancer_E_storm_effect', 'weaver_default_Q_aoe_effect', 'titan_slowzone_effect' },
  { 'parasite_aoe_effect', 'dreamer_ult_aoe_friendly_effect', 'kom_default_ult_cage_AOE2_effect',
    'dancer_R_AOE_effect', 'creature_default_R_aoe_effect', 'druid_default_W_aura' },
}
local RINGS = BATCHES[BATCH]
local RING_SECONDS = 5
-- Muzzy's list to go through if this isn't it: dancer_targeting_ring (_small / _large), savage_w_teleportRing_persistent_blue,
-- HuTank_Q_PetReturn_rangeRing, HuTank_Ult_targeting_ring, destroyer_targeting_ring (_large), deepone_target_ring_effect,
-- druid_W_aura, bloodmage_W_circle_effect, artist_butterfly_ring, foresight_aura_effect_blue, SnowQueen_R_SlowZone,
-- titan_slowzone_effect. Tried: only golem_ult_targeting_range_indicator showed, briefly, and it isn't what he wants
local EDGE_CRYSTALS = 0        -- little crystals on the real edge, for measuring only (Muzzy: no dots)
local EDGE_CRYSTAL_SCALE = 0.25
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

-- ---- the aura ----
M.shapers = M.shapers or {}    -- per player: the aura he has now
M.auraNext = M.auraNext or 0

-- how many pillars reach this spot: his own team's, the other team's
local function pillarsAt(pos, team)
  local own, other = 0, 0
  for _, p in pairs(M.pillars) do
    local dx, dy = pos.x - p.pos.x, pos.y - p.pos.y
    if dx * dx + dy * dy <= AURA_RADIUS * AURA_RADIUS then
      if p.team == team then own = own + 1 else other = other + 1 end
    end
  end
  return own, other
end

-- more pillars count at once; fewer only after AURA_STAYS seconds
local function keep(held, count, t)
  if count >= held.count then held.count, held.till = count, t + AURA_STAYS
  elseif t >= held.till then held.count = count end
  return held.count
end

-- give the shaper this much of a stat from us, instead of what he had from us before
local function setStat(s, stat, amount)
  local had = s.stats[stat]
  if had and had.amount == amount then return false end
  if had then pcall(nAttribute.RemoveAttributeModifier, s.id, had.token); s.stats[stat] = nil end
  if amount > 0 then
    s.stats[stat] = { amount = amount, token = nAttribute.AddAttributeModifier(s.id, nAttributeType[stat], amount, nAttributeOp.kAdd) }
  end
  return had ~= nil or amount > 0
end

-- the ring this pillar should show now. Names must be exactly as in fx_all.js (often with _default_ in them)
local function showRing(p, t)
  if not p.caster then return end  -- a pillar from before this version
  p.born = p.born or t
  local step = math.floor((t - p.born) / RING_SECONDS)
  local turn = step % #RINGS + 1
  local name = RINGS[turn]
  if p.ringName == name and p.ringStep == step then return end
  p.ringStep = step
  local before = p.rings or {}
  p.ringName, p.rings = name, {}
  for _, full in ipairs({ name }) do
    local ok, e = pcall(function()
      return nEffect.CreateEffect(true, asset(full .. '.ServerEventDef'), kObjIDNone, p.pos, kZeroVector, p.caster, p.team, 0, kObjIDNone, kZeroVector, 0)
    end)
    if ok and e then p.rings[#p.rings + 1] = e end
    if #M.notes < 30 then note(string.format('ring at %.1f s: pillar %d shows %d %s, %s', t, p.number, turn, full, tostring(e))) end
  end
  -- the old one goes after the new one is there, so it doesn't blink
  for _, e in ipairs(before) do pcall(nEffect.DestroyEffect, kObjIDNone, false, e) end
end

local function auraTick()
  local t = now()
  if t < M.auraNext then return end
  M.auraNext = t + 0.2
  for _, p in pairs(M.pillars) do showRing(p, t) end
  for player = 0, 9 do
    local id = nPlayer.GetPlayerControlledObjectID(player)
    if id ~= nil and id ~= kObjIDNone then
      local s = M.shapers[player]
      if not s or s.id ~= id then
        s = { id = id, stats = {}, own = { count = 0, till = 0 }, other = { count = 0, till = 0 } }
        M.shapers[player] = s
      end
      local own, other = 0, 0
      if nGameObject.IsAlive(id) then
        own, other = pillarsAt(nGameObject.GetPosition(id), nGameObject.GetTeam(id))
        own, other = keep(s.own, own, t), keep(s.other, other, t)
      else
        s.own.count, s.other.count = 0, 0
      end
      local faster = setStat(s, 'MovementSpeedPercentIncrease', own * ALLY_SPEED)
      local slower = setStat(s, 'MovementSpeedPercentDecrease', math.min(other * ENEMY_SLOW, SLOW_LIMIT))
      if (faster or slower) and #M.notes < 30 then
        note(string.format('aura at %.1f s: player %d, own pillars %d, enemy pillars %d, movement now %.2f', t, player, own, other,
          nAttribute.GetDerivedAttributeValue(id, nDerivedAttributeType.Movespeed) or -1))
      end
      -- the game's own "hasted" picture on whoever is sped up
      if own > 0 and not s.picture then
        local ok, e = pcall(nEffect.CreateEffect, true, asset('status_hasted.ServerEventDef'), id, kZeroVector, kZeroVector, id,
          nGameObject.GetTeam(id), 0, kObjIDNone, kZeroVector, 0)
        s.picture = ok and e or nil
      elseif own == 0 and s.picture then
        pcall(nEffect.DestroyEffect, id, false, s.picture)
        s.picture = nil
      end
    end
  end
end
local function auraSafe()
  local ok, err = pcall(auraTick)
  if not ok and M.auraError ~= tostring(err) then M.auraError = tostring(err); note('aura ERROR ' .. M.auraError) end
end

-- the aura has to look around many times a second, this file only runs every few seconds: so it rides on the waiting
-- of the game's own scripts, and the pillar's long wait is cut into short ones
M.wait = M.wait or nThread.WaitForXSeconds
nThread.WaitForXSeconds = function(seconds, ...)
  auraSafe()
  if type(seconds) ~= 'number' or math.abs(seconds - PILLAR_SECONDS) > 0.01 then return M.wait(seconds, ...) end
  local till = now() + seconds
  while till - now() > 0.3 do
    M.wait(0.25, ...)
    auraSafe()
  end
  return M.wait(math.max(till - now(), 0.03), ...)
end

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
  p.caster = nPlayer.GetPlayerControlledObjectID(0)
  for i = 1, EDGE_CRYSTALS do
    local a = i * 2 * math.pi / EDGE_CRYSTALS
    local spot = nVector.create(pos.x + AURA_RADIUS * math.cos(a), pos.y + AURA_RADIUS * math.sin(a), pos.z)
    local made, e = pcall(M.create, crystal, team, spot, turn, EDGE_CRYSTAL_SCALE)
    if made then p.extras[#p.extras + 1] = e end
  end
  M.pillars[tostring(id)] = p
  return id
end
nObjectManager.RemoveObjectById = function(id, ...)
  local p = M.pillars[tostring(id)]
  if p then
    M.pillars[tostring(id)] = nil
    if p.circle then pcall(nEffect.DestroyEffect, p.circleOn, false, p.circle) end
    if p.rings then for _, e in ipairs(p.rings) do pcall(nEffect.DestroyEffect, p.carrier or kObjIDNone, false, e) end end
    for _, extra in ipairs(p.extras) do pcall(M.remove, extra) end
  end
  return M.remove(id, ...)
end

auraSafe()
local ok, err = pcall(checkWalls)
if not ok then note('check ERROR ' .. tostring(err)) end
local report = 'muzilius: test 12 (speed aura, area effects batch ' .. BATCH .. ') on, looks ' .. CRYSTAL_SHOWN .. ' m, wall now ' .. WALL_RADII[M.try] .. ' m, pillars so far ' .. M.made
for _, text in ipairs(M.notes) do report = report .. '\nmuzilius: ' .. text end
M.notes = {}
return report
