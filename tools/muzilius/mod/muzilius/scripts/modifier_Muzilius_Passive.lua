-- Muzilius has no passive ability (DECIDED: "none now"). This is his engine room: it refills his pillars and gives
-- everyone near a pillar its aura, five times a second. Numbers: ability_Muzilius_Q_Pillar.
require( "Abilities!ability_Muzilius_Q_Pillar.lua" )
require( "Modifiers!modifier_Muzilius_Q_Pillar.lua" )
modifier_Muzilius_Passive = nAbility.create()
local M = modifier_Muzilius_Passive
M.duration = { 0 }
M.icon = "Heroes/Sculptor/shared/ui/textures/sculptor_p_active_full.dds"
M.localizedGroup = nUtil.SPID( "muzilius" )
M.localizedName = nUtil.ToGUID( "0x4d5a0008" )
M.localizedDescription = nUtil.ToGUID( "0x4d5a0009" )
M.localizedShortDescription = nUtil.ToGUID( "0x4d5a0009" )
M.deactivationType = nDeactivationType.OnAgentDestroyed
M.activationType = nActivationType.Unique
M.descriptors = nDescriptors.IsPassive
M.every = 0.2
M.q = nUtil.SPID( "ability_Muzilius_Q_Pillar" )
M.heldMod = nUtil.SPID( "modifier_Muzilius_Q_Held" )
M.refillMod = nUtil.SPID( "modifier_Muzilius_Q_Refill" )
M.aimMod = nUtil.SPID( "modifier_Muzilius_Q_Aim" )
M.hasteEffect = nUtil.GetAsset( "status_hasted.ServerEventDef" )
nAbility.RegisterAbility( "modifier_Muzilius_Passive" )

local function heldNow( p )
  local id = nModifier.GetFirstModifierByGUID( p.myObjectID, modifier_Muzilius_Passive.heldMod )
  if id == nil or id == kObjIDNone then return 0 end
  return nModifier.GetStackCount( id ), id
end
local function addPillar( p )
  nModifier.RequestModifier( p.myObjectID, p.myObjectID, modifier_Muzilius_Passive.heldMod, p.snapshot, p.qRank, kZeroVector, nil )
end

local function refill( p, t )
  local m, q = modifier_Muzilius_Passive, ability_Muzilius_Q_Pillar
  local rank = nAbility.GetAbilityRank( p.myObjectID, m.q )
  if rank == nil or rank < 1 then return end
  local most = nAbility.GetRankedValue( q.held, rank )
  if rank ~= p.qRank then  -- learned (all of them at once) or ranked up (what the rank adds)
    local more = most - ( p.qRank and nAbility.GetRankedValue( q.held, p.qRank ) or 0 )
    p.qRank = rank
    for _ = 1, more do addPillar( p ) end
    return
  end
  if heldNow( p ) >= most then p.refillAt = nil return end
  if p.refillAt == nil then
    local wait = q.Hasted( p.myObjectID, nAbility.GetRankedValue( q.refill, rank ) )
    p.refillAt = t + wait
    p.modParams = nTable.CreateTable()
    nTable.SetTableValue( p.modParams, "givenDuration", wait )
    nModifier.RequestModifier( p.myObjectID, p.myObjectID, m.refillMod, p.snapshot, rank, kZeroVector, p.modParams )
  elseif t >= p.refillAt then
    p.refillAt = nil
    addPillar( p )
  end
end

-- the bar under his health (Renzo's Inspiration): pillars ready / the most he can hold at this rank
local function bar( p )
  local m, q, me = modifier_Muzilius_Passive, ability_Muzilius_Q_Pillar, p.myObjectID
  local rank = math.max( nAbility.GetAbilityRank( me, m.q ) or 1, 1 )
  local off = nAbility.GetRankedValue( q.held, rank ) - nGameObject.GetMaxResourcePoints( me )
  if off ~= 0 then
    if p.barToken ~= nil then nAttribute.RemoveAttributeModifier( me, p.barToken ) end
    p.barAdds = ( p.barAdds or 0 ) + off
    p.barToken = nAttribute.AddAttributeModifier( me, nAttributeType.MaxResourcePoints, p.barAdds, nAttributeOp.kAdd )
  end
  local ready = heldNow( p )
  if nGameObject.GetResourcePoints( me ) ~= ready then nGameObject.SetResourcePoints( me, ready ) end
end

-- ---- the auras: one table for the whole match, so two Muzilius never count a pillar twice ----
muzilius_auras = muzilius_auras or { next = 0, shapers = {} }

-- give a shaper this much of a stat from the pillars, instead of what he had from them
local function setStat( s, stat, amount )
  local had = s.stats[ stat ]
  if had ~= nil and had.amount == amount then return end
  if had ~= nil then nAttribute.RemoveAttributeModifier( s.id, had.token ) s.stats[ stat ] = nil end
  if amount > 0 then
    s.stats[ stat ] = { amount = amount, token = nAttribute.AddAttributeModifier( s.id, nAttributeType[ stat ], amount, nAttributeOp.kAdd ) }
  end
end
-- more pillars count at once, fewer only after auraStays seconds
local function keep( had, count, t )
  if count >= had.count then
    had.count, had.till = count, t + ability_Muzilius_Q_Pillar.auraStays
  elseif t >= had.till then
    had.count = count
  end
  return had.count
end

local function auras( t )
  local all, q = muzilius_auras, ability_Muzilius_Q_Pillar
  if t < all.next then return end
  all.next = t + modifier_Muzilius_Passive.every * 0.9
  for player = 0, 9 do
    local id = nPlayer.GetPlayerControlledObjectID( player )
    if id ~= nil and id ~= kObjIDNone then
      local s = all.shapers[ player ]
      if s == nil or s.id ~= id then
        s = { id = id, stats = {}, good = { count = 0, till = 0 }, bad = { count = 0, till = 0 } }
        all.shapers[ player ] = s
      end
      local good, bad = 0, 0
      if nGameObject.IsAlive( id ) then
        local at, team = nGameObject.GetPosition( id ), nGameObject.GetTeam( id )
        for _, pillar in ipairs( muzilius_pillars ) do
          local dx, dy = at.x - pillar.pos.x, at.y - pillar.pos.y
          if pillar.aura == "speed" and dx * dx + dy * dy <= q.auraRadius * q.auraRadius then
            if pillar.team == team then good = good + 1 else bad = bad + 1 end
          end
        end
        good, bad = keep( s.good, good, t ), keep( s.bad, bad, t )
      else
        s.good.count, s.bad.count = 0, 0
      end
      setStat( s, "MovementSpeedPercentIncrease", good * q.allySpeed )
      setStat( s, "MovementSpeedPercentDecrease", math.min( bad * q.enemySlow, q.slowLimit ) )
      if good > 0 and s.picture == nil then
        s.picture = nEffect.CreateEffect( true, modifier_Muzilius_Passive.hasteEffect, id, kZeroVector, kZeroVector, id,
          nGameObject.GetTeam( id ), 0, kObjIDNone, kZeroVector, 0 )
      elseif good == 0 and s.picture ~= nil then
        nEffect.DestroyEffect( id, false, s.picture )
        s.picture = nil
      end
    end
  end
end

-- dark icons (his wish): Q with no pillar ready counts down to the next one, E with none standing stays dark.
-- A cooldown is the only thing that darkens an icon; the game does the same for Viridian's knives
M.eAbility = nUtil.SPID( "ability_Muzilius_E_Explode" )
M.eDark = 1  -- seconds, set again and again while nothing stands
local function darken( p, t )
  local m, q, me = modifier_Muzilius_Passive, ability_Muzilius_Q_Pillar, p.myObjectID
  if p.qRank ~= nil then
    local empty = heldNow( p ) == 0 and p.refillAt or nil
    if empty ~= p.qDark then
      p.qDark = empty
      local ready = ( muzilius_cast[ tostring( me ) ] or -99 ) + q.Hasted( me, q.cooldown[ 1 ] )  -- the wait after a cast still counts
      nAbility.SetCooldownRemaining( me, math.max( 0, ( empty or 0 ) - t, ready - t ), m.q )
    end
  end
  local rank = nAbility.GetAbilityRank( me, m.eAbility )
  if rank == nil or rank < 1 then return end
  local stands = false
  for _, pillar in ipairs( muzilius_pillars ) do
    if pillar.caster == me and not pillar.over then stands = true end
  end
  if stands then
    if p.eDarkUntil ~= nil then
      p.eDarkUntil = nil
      nAbility.SetCooldownRemaining( me, 0, m.eAbility )
    end
  elseif p.eDarkUntil == nil or t > p.eDarkUntil - m.eDark / 2 then
    p.eDarkUntil = t + m.eDark
    nAbility.SetCooldownRemaining( me, m.eDark, m.eAbility )
  end
end

M[ nAbilityFns.Activate ] = function( p )
  nGameObject.SetResourcePoints( p.myObjectID, 0 )  -- none until Q is learned
end
-- by name, so an edit pushed into a running match counts at once (tools/muzilius/live.js)
M.Step = function( p, t )
  refill( p, t )
  darken( p, t )
  bar( p )
  auras( t )
end
M[ nAbilityFns.Tick ] = function( p )
  local m = modifier_Muzilius_Passive
  coroutine.yield()
  nModifier.RequestModifier( p.myObjectID, p.myObjectID, m.aimMod, p.snapshot, 1, kZeroVector, nil )
  while true do
    m.Step( p, nGameSimulator.GetGameTime() )
    nThread.WaitForXSeconds( m.every, kObjIDNone )
  end
end
