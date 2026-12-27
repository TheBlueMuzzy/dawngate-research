-- Muzilius's passive: Armor and Magic Resistance for every other shaper, friend or enemy, in each of his rings
-- (DECIDED: one shaper in two rings counts twice, and it may add up to something big).
-- It is also his engine room: it refills his pillars and gives everyone near a pillar its aura, five times a second.
require( "Abilities!ability_Muzilius_Q_Pillar.lua" )
require( "Modifiers!modifier_Muzilius_Q_Pillar.lua" )
modifier_Muzilius_Passive = nAbility.create()
local M = modifier_Muzilius_Passive
-- ===== values to play with =====
M.resistFirst = 3     -- Armor and Magic Resistance per shaper per pillar at level 1
M.resistLast = 6      -- and at level 20, in even steps
M.resistStays = 2     -- seconds each of them still counts after the shaper left that ring, or the pillar is gone (DECIDED)
-- ===============================
M.duration = { 0 }
M.icon = "Heroes/Sculptor/shared/ui/textures/sculptor_p_active_full.dds"
M.localizedGroup = nUtil.SPID( "muzilius" )
M.localizedName = nUtil.ToGUID( "0x4d5a0008" )
M.localizedDescription = nUtil.ToGUID( "0x4d5a0009" )
M.localizedShortDescription = nUtil.ToGUID( "0x4d5a0013" )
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

M.Resist = function( who )
  local m = modifier_Muzilius_Passive
  local level = 1
  if who ~= nil and who ~= kObjIDNone then level = nGameObject.GetPlayerLevel( who ) or 1 end
  return m.resistFirst + ( m.resistLast - m.resistFirst ) * math.max( 0, math.min( 19, level - 1 ) ) / 19
end
M[ nAbilityFns.TranslateToken ] = function( p )
  p.translatedToken = 0
  if p.token == "resist" then p.translatedToken = modifier_Muzilius_Passive.Resist( p.myObjectID ) end
  if p.token == "stays" then p.translatedToken = modifier_Muzilius_Passive.resistStays end
  return p.translatedToken
end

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
local function setStat( s, stat, amount, op )
  local had = s.stats[ stat ]
  if had ~= nil and had.amount == amount then return end
  if had ~= nil then nAttribute.RemoveAttributeModifier( s.id, had.token ) s.stats[ stat ] = nil end
  if amount ~= 0 then
    s.stats[ stat ] = { amount = amount, token = nAttribute.AddAttributeModifier( s.id, nAttributeType[ stat ], amount, op or nAttributeOp.kAdd ) }
  end
end
-- more counts at once, less only after auraStays seconds
local function keep( s, name, amount, t )
  local had = s.kept[ name ] or { amount = 0, till = 0 }
  s.kept[ name ] = had
  if amount >= had.amount then
    had.amount, had.till = amount, t + ability_Muzilius_Q_Pillar.auraStays
  elseif t >= had.till then
    had.amount = amount
  end
  return had.amount
end

muzilius_touched = muzilius_touched or {}  -- per Muzilius: "pillar/player" = until when it counts
local function auras( t )
  local all, q, w = muzilius_auras, ability_Muzilius_Q_Pillar, ability_Muzilius_W_Aura
  if t < all.next then return end
  all.next = t + modifier_Muzilius_Passive.every * 0.9
  local pulse = t >= ( all.pulse or 0 )  -- healing and shred go once a second
  if pulse then all.pulse = math.max( ( all.pulse or t ) + 1, t + 0.5 ) end  -- keeps exact time
  for player = 0, 9 do
    local id = nPlayer.GetPlayerControlledObjectID( player )
    if id ~= nil and id ~= kObjIDNone then
      local s = all.shapers[ player ]
      if s == nil or s.id ~= id or s.kept == nil then
        s = { id = id, stats = {}, kept = {}, shred = 0, shredTill = 0 }
        all.shapers[ player ] = s
      end
      local good, bad = { speed = 0, attack = 0 }, { speed = 0, attack = 0 }
      local heals, shred, most = {}, 0, 0
      local alive = nGameObject.IsAlive( id )
      if alive then
        local at, team = nGameObject.GetPosition( id ), nGameObject.GetTeam( id )
        for _, pillar in ipairs( muzilius_pillars ) do
          local dx, dy = at.x - pillar.pos.x, at.y - pillar.pos.y
          local circle, much, aura = pillar.circle or q.auraRadius, pillar.strength or 1, pillar.aura
          if dx * dx + dy * dy <= circle * circle then
            local ally, rank = pillar.team == team, w.Rank( pillar.caster )
            local his = tostring( pillar.caster )
            if his ~= tostring( id ) then  -- the passive: this shaper in this ring, each with a clock of its own
              muzilius_touched[ his ] = muzilius_touched[ his ] or {}
              muzilius_touched[ his ][ tostring( pillar.key ) .. "/" .. player ] = t + modifier_Muzilius_Passive.resistStays
            end
            local function of( list ) return nAbility.GetRankedValue( list, rank ) * much end
            if aura == "heal" then
              if ally then
                local h = heals[ tostring( pillar.caster ) ] or { amount = 0, snapshot = pillar.snapshot }
                heals[ tostring( pillar.caster ) ] = h
                h.amount = h.amount + of( w.heal ) + nAttribute.GetAttributeValue( pillar.caster, nAttributeType.Power ) * w.healCoefficient * much
              else
                shred, most = shred + of( w.shred ), math.max( most, nAbility.GetRankedValue( w.shredMost, rank ) )
              end
            elseif ally then
              good[ aura ] = good[ aura ] + of( aura == "speed" and w.allySpeed or w.allyAttack )
            else
              bad[ aura ] = bad[ aura ] + of( aura == "speed" and w.enemySlow or w.enemyAttack )
            end
          end
        end
        if pulse then
          for _, h in pairs( heals ) do nGameObject.HealDamage( h.snapshot, id, h.amount, 0, 0, false, false, false, false ) end
          if shred > 0 then s.shred, s.shredTill = math.max( s.shred, math.min( most, s.shred + shred ) ), t + w.shredStays end
        end
      else
        s.kept, s.shredTill = {}, 0
      end
      if t >= s.shredTill then s.shred = 0 end
      local faster = keep( s, "MovementSpeedPercentIncrease", good.speed, t )
      setStat( s, "MovementSpeedPercentIncrease", faster )
      setStat( s, "MovementSpeedPercentDecrease", math.min( keep( s, "MovementSpeedPercentDecrease", bad.speed, t ), w.slowLimit ) )
      setStat( s, "AttackSpeedIncrease", keep( s, "AttackSpeedIncrease", good.attack, t ) )
      setStat( s, "AttackSpeedDecrease", math.min( keep( s, "AttackSpeedDecrease", bad.attack, t ), w.slowLimit ), nAttributeOp.kMultiplyAdd )
      setStat( s, "ArmorReductionPercentDecrease", -s.shred )  -- the game wants a minus here
      setStat( s, "MagicResistReductionPercentDecrease", -s.shred )
      if faster > 0 and s.picture == nil then
        s.picture = nEffect.CreateEffect( true, modifier_Muzilius_Passive.hasteEffect, id, kZeroVector, kZeroVector, id,
          nGameObject.GetTeam( id ), 0, kObjIDNone, kZeroVector, 0 )
      elseif faster == 0 and s.picture ~= nil then
        nEffect.DestroyEffect( id, false, s.picture )
        s.picture = nil
      end
    end
  end
  for _, s in pairs( all.shapers ) do  -- the passive
    if nGameObject.IsAlive( s.id ) then
      local much, mine = 0, muzilius_touched[ tostring( s.id ) ] or {}
      for pair, till in pairs( mine ) do
        if t < till then much = much + 1 else mine[ pair ] = nil end
      end
      much = much > 0 and much * modifier_Muzilius_Passive.Resist( s.id ) or 0
      setStat( s, "PhysicalDamageReduction", much )
      setStat( s, "MagicalDamageReduction", much )
    end
  end
end

-- dark icons (his wish): Q with no pillar ready counts down to the next one. (E with none standing: a cooldown shows a number, he said no.)
-- A cooldown is the only thing that darkens an icon; the game does the same for Viridian's knives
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
