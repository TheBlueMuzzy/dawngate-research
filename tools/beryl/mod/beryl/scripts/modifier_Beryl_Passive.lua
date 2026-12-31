-- Beryl's passive: Armor and Magic Resistance for every other shaper, friend or enemy, in each of her rings
-- (DECIDED: one shaper in two rings counts twice, and it may add up to something big).
-- It is also her engine room: it refills her pillars and gives everyone near a pillar its aura, five times a second.
require( "Abilities!ability_Beryl_Q_Pillar.lua" )
require( "Modifiers!modifier_Beryl_Q_Pillar.lua" )
modifier_Beryl_Passive = nAbility.create()
local M = modifier_Beryl_Passive
-- ===== values to play with =====
M.resistFirst = 3     -- Armor and Magic Resistance per shaper per pillar at level 1
M.resistLast = 6      -- and at level 20, in even steps
M.resistStays = 2     -- seconds each of them still counts after the shaper left that ring, or the pillar is gone (DECIDED)
-- ===============================
M.duration = { 0 }
M.icon = "Heroes/Sculptor/beryl/icons/beryl_p.dds"
M.localizedGroup = nUtil.SPID( "beryl" )
M.localizedName = nUtil.ToGUID( "0x4d5a0008" )
M.localizedDescription = nUtil.ToGUID( "0x4d5a0009" )
M.localizedShortDescription = nUtil.ToGUID( "0x4d5a0013" )
M.deactivationType = nDeactivationType.OnAgentDestroyed
M.activationType = nActivationType.Unique
M.descriptors = nDescriptors.IsPassive
M.every = 0.2
M.q = nUtil.SPID( "ability_Beryl_Q_Pillar" )
M.heldMod = nUtil.SPID( "modifier_Beryl_Q_Held" )
M.refillMod = nUtil.SPID( "modifier_Beryl_Q_Refill" )
M.aimMod = nUtil.SPID( "modifier_Beryl_Q_Aim" )
M.hasteEffect = nUtil.GetAsset( "status_hasted.ServerEventDef" )
nAbility.RegisterAbility( "modifier_Beryl_Passive" )

M.Resist = function( who )
  local m = modifier_Beryl_Passive
  local level = 1
  if who ~= nil and who ~= kObjIDNone then level = nGameObject.GetPlayerLevel( who ) or 1 end
  return m.resistFirst + ( m.resistLast - m.resistFirst ) * math.max( 0, math.min( 19, level - 1 ) ) / 19
end
M[ nAbilityFns.TranslateToken ] = function( p )
  p.translatedToken = 0
  if p.token == "resist" then p.translatedToken = modifier_Beryl_Passive.Resist( p.myObjectID ) end
  if p.token == "stays" then p.translatedToken = modifier_Beryl_Passive.resistStays end
  return p.translatedToken
end

local function heldNow( p )
  local id = nModifier.GetFirstModifierByGUID( p.myObjectID, modifier_Beryl_Passive.heldMod )
  if id == nil or id == kObjIDNone then return 0 end
  return nModifier.GetStackCount( id ), id
end
local function addPillar( p )
  nModifier.RequestModifier( p.myObjectID, p.myObjectID, modifier_Beryl_Passive.heldMod, p.snapshot, p.qRank, kZeroVector, nil )
end

local function refill( p, t )
  local m, q = modifier_Beryl_Passive, ability_Beryl_Q_Pillar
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

-- the bar under her health (Renzo's Inspiration): pillars ready / the most she can hold at this rank
local function bar( p )
  local m, q, me = modifier_Beryl_Passive, ability_Beryl_Q_Pillar, p.myObjectID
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

-- ---- the auras: one table for the whole match, so two Beryl never count a pillar twice ----
beryl_auras = beryl_auras or { next = 0, shapers = {} }

-- give a shaper this much of a stat from the pillars, instead of what she had from them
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
    had.amount, had.till = amount, t + ability_Beryl_Q_Pillar.auraStays
  elseif t >= had.till then
    had.amount = amount
  end
  return had.amount
end

-- the auras she carries, once W is learned: each kind of her own pillars' auras she stands in, and W.carried seconds longer.
-- One of each kind, as strong as the pillar's. Per Beryl and kind: { caster, team, pos, aura, circle, strength, own }
beryl_own = beryl_own or {}
-- its ring around her: place 1 = at the true reach, 2 and 3 just inside it, nil = none
local function ownRing( p, aura, place )
  local me = p.myObjectID
  p.ownRings = p.ownRings or {}
  local r = p.ownRings[ aura ] or {}
  p.ownRings[ aura ] = r
  if place == r.place then return end
  local function wipe( e ) if e ~= nil then nEffect.DestroyEffect( me, false, e ) end end
  local function play( name ) return nEffect.CreateEffect( true, nUtil.GetAsset( name .. ".ServerEventDef" ), me, kZeroVector, kZeroVector, me, p.myTeam, 0, kObjIDNone, kZeroVector, 0 ) end
  wipe( r.now ) wipe( r.flames )
  r.place, r.now, r.flames = place, nil, nil
  if place == nil then return end
  r.now = play( "beryl_carry_" .. aura .. "_" .. place )  -- mod.json effects, art/effects.js: it stays until it is taken away
  -- the pillars' flames, very faint, only on the outer ring: more of them would blur the lines into one
  if place == 1 then
    r.flames = play( "beryl_own_" .. aura )
    if r.flames ~= nil then nGameObject.SetScale( r.flames, ability_Beryl_W_Aura.ownRadius / 10 ) end
  end
end
local function ownAura( p, t )
  local w, q, me = ability_Beryl_W_Aura, ability_Beryl_Q_Pillar, p.myObjectID
  local mine, at = tostring( me ), nGameObject.GetPosition( me )
  if p.carry == nil or not nGameObject.IsAlive( me ) or ( nAbility.GetAbilityRank( me, w.me ) or 0 ) < 1 then
    p.carry, p.gained = {}, {}
  end
  if nGameObject.IsAlive( me ) and ( nAbility.GetAbilityRank( me, w.me ) or 0 ) >= 1 then
    for _, x in ipairs( beryl_pillars ) do
      local dx, dy, circle = at.x - x.pos.x, at.y - x.pos.y, x.circle or q.auraRadius
      if tostring( x.caster ) == mine and dx * dx + dy * dy <= circle * circle then
        local had, strength = p.carry[ x.aura ], x.strength or 1
        if had ~= nil and had.at == t then strength = math.max( strength, had.strength ) end  -- in two of a kind: once, the stronger one
        if had == nil then p.gained[ #p.gained + 1 ] = x.aura end  -- the order she got them in; standing in it again changes nothing
        p.carry[ x.aura ] = { at = t, till = t + w.carried, strength = strength }
      end
    end
  end
  local place = {}  -- which ring each one draws: the oldest outside, at the true reach
  for i = #p.gained, 1, -1 do
    if t >= p.carry[ p.gained[ i ] ].till then p.carry[ p.gained[ i ] ] = nil table.remove( p.gained, i ) end
  end
  for i, aura in ipairs( p.gained ) do place[ aura ] = i end
  for _, aura in ipairs( w.order ) do
    local c = p.carry[ aura ]
    beryl_own[ mine .. "/" .. aura ] = c and { caster = me, team = p.myTeam, pos = at, aura = aura, circle = w.ownRadius, strength = c.strength, own = true } or nil
    ownRing( p, aura, place[ aura ] )
  end
end

beryl_touched = beryl_touched or {}  -- per Beryl: "pillar/player" = until when it counts
local function auras( t )
  local all, q, w = beryl_auras, ability_Beryl_Q_Pillar, ability_Beryl_W_Aura
  if t < all.next then return end
  all.next = t + modifier_Beryl_Passive.every * 0.9
  local pulse = t >= ( all.pulse or 0 )  -- the Armor loss goes once a second
  if pulse then all.pulse = math.max( ( all.pulse or t ) + 1, t + 0.5 ) end  -- keeps exact time
  local sources = {}
  for _, x in ipairs( beryl_pillars ) do sources[ #sources + 1 ] = x end
  for _, x in pairs( beryl_own ) do sources[ #sources + 1 ] = x end
  for player = 0, 9 do
    local id = nPlayer.GetPlayerControlledObjectID( player )
    if id ~= nil and id ~= kObjIDNone then
      local s = all.shapers[ player ]
      if s == nil or s.id ~= id or s.kept == nil then
        s = { id = id, stats = {}, kept = {}, shred = 0, shredTill = 0 }
        all.shapers[ player ] = s
      end
      local good, bad = { speed = 0, attack = 0, heal = 0 }, { speed = 0, attack = 0 }
      local goodOwn, badOwn = { speed = 0, attack = 0, heal = 0 }, { speed = 0, attack = 0 }  -- from the aura around her: ends at once
      local shred, most = 0, 0
      local alive = nGameObject.IsAlive( id )
      if alive then
        local at, team = nGameObject.GetPosition( id ), nGameObject.GetTeam( id )
        for _, pillar in ipairs( sources ) do
          local dx, dy = at.x - pillar.pos.x, at.y - pillar.pos.y
          local circle, much, aura = pillar.circle or q.auraRadius, pillar.strength or 1, pillar.aura
          if dx * dx + dy * dy <= circle * circle then
            local ally, rank = pillar.team == team, w.Rank( pillar.caster )
            local his = tostring( pillar.caster )
            if not pillar.own and his ~= tostring( id ) then  -- the passive: this shaper in this ring, each with a clock of its own
              beryl_touched[ his ] = beryl_touched[ his ] or {}
              beryl_touched[ his ][ tostring( pillar.key ) .. "/" .. player ] = t + modifier_Beryl_Passive.resistStays
            end
            local function of( list ) return nAbility.GetRankedValue( list, rank ) * much end
            local good, bad = pillar.own and goodOwn or good, pillar.own and badOwn or bad
            if aura == "heal" then
              if ally then
                local each = nAbility.GetRankedValue( w.heal, rank ) + nAttribute.GetAttributeValue( pillar.caster, nAttributeType.Power ) * w.healCoefficient
                good.heal = good.heal + each * ( much > 1 and ability_Beryl_R_Slam.HealStronger( pillar.caster ) or much )  -- more than 1 = her R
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
          if shred > 0 then s.shred, s.shredTill = math.max( s.shred, math.min( most, s.shred + shred ) ), t + w.shredStays end
        end
      else
        s.kept, s.shredTill = {}, 0
      end
      if t >= s.shredTill then s.shred = 0 end
      local faster = keep( s, "MovementSpeedPercentIncrease", good.speed, t ) + goodOwn.speed
      setStat( s, "MovementSpeedPercentIncrease", faster )
      setStat( s, "MovementSpeedPercentDecrease", math.min( keep( s, "MovementSpeedPercentDecrease", bad.speed, t ) + badOwn.speed, w.slowLimit ) )
      setStat( s, "AttackSpeedIncrease", keep( s, "AttackSpeedIncrease", good.attack, t ) + goodOwn.attack )
      setStat( s, "HealthRegen", ( keep( s, "HealthRegen", good.heal, t ) + goodOwn.heal ) * 5 )  -- the game counts it per 5 seconds
      setStat( s, "AttackSpeedDecrease", math.min( keep( s, "AttackSpeedDecrease", bad.attack, t ) + badOwn.attack, w.slowLimit ), nAttributeOp.kMultiplyAdd )
      setStat( s, "ArmorReductionPercentDecrease", -s.shred )  -- the game wants a minus here
      setStat( s, "MagicResistReductionPercentDecrease", -s.shred )
      if faster > 0 and s.picture == nil then
        s.picture = nEffect.CreateEffect( true, modifier_Beryl_Passive.hasteEffect, id, kZeroVector, kZeroVector, id,
          nGameObject.GetTeam( id ), 0, kObjIDNone, kZeroVector, 0 )
      elseif faster == 0 and s.picture ~= nil then
        nEffect.DestroyEffect( id, false, s.picture )
        s.picture = nil
      end
    end
  end
  for _, s in pairs( all.shapers ) do  -- the passive
    if nGameObject.IsAlive( s.id ) then
      local much, mine = 0, beryl_touched[ tostring( s.id ) ] or {}
      for pair, till in pairs( mine ) do
        if t < till then much = much + 1 else mine[ pair ] = nil end
      end
      much = much > 0 and much * modifier_Beryl_Passive.Resist( s.id ) or 0
      setStat( s, "PhysicalDamageReduction", much )
      setStat( s, "MagicalDamageReduction", much )
    end
  end
end

-- dark icons (Muzzy asked): Q with no pillar ready counts down to the next one. (E with none standing: a cooldown shows a number, he said no.)
-- A cooldown is the only thing that darkens an icon; the game does the same for Viridian's knives
local function darken( p, t )
  local m, q, me = modifier_Beryl_Passive, ability_Beryl_Q_Pillar, p.myObjectID
  if p.qRank ~= nil then
    local empty = heldNow( p ) == 0 and p.refillAt or nil
    if empty ~= p.qDark then
      p.qDark = empty
      local ready = ( beryl_cast[ tostring( me ) ] or -99 ) + q.cooldown[ 1 ]  -- the wait after a cast still counts
      nAbility.SetCooldownRemaining( me, math.max( 0, ( empty or 0 ) - t, ready - t ), m.q )
    end
  end
end

M[ nAbilityFns.Activate ] = function( p )
  nGameObject.SetResourcePoints( p.myObjectID, 0 )  -- none until Q is learned
end
-- by name, so an edit pushed into a running match counts at once (tools/beryl/live.js)
M.Step = function( p, t )
  refill( p, t )
  darken( p, t )
  bar( p )
  ability_Beryl_W_Aura.Arms( p.myObjectID, t )
  ownAura( p, t )
  auras( t )
end
M[ nAbilityFns.Tick ] = function( p )
  local m = modifier_Beryl_Passive
  coroutine.yield()
  nModifier.RequestModifier( p.myObjectID, p.myObjectID, m.aimMod, p.snapshot, 1, kZeroVector, nil )
  while true do
    m.Step( p, nGameSimulator.GetGameTime() )
    nThread.WaitForXSeconds( m.every, kObjIDNone )
  end
end
