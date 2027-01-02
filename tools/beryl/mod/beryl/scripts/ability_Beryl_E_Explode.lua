-- Beryl E: one press blows up the pillar under the cursor. No cooldown: the aim is the price (DECIDED).
require( "Abilities!ability_Beryl_Q_Pillar.lua" )
require( "Modifiers!modifier_Beryl_Q_Pillar.lua" )
ability_Beryl_E_Explode = nAbility.create()
local E = ability_Beryl_E_Explode

-- ===== values to play with =====
E.range = { 20.6 }             -- how far away the pillar may be: the same as Q.range (DECIDED)
E.damage = { 40, 55, 75, 90, 110 }  -- every blast does all of it, also on the same enemy (DECIDED: no half rule)
E.damageCoefficient = 0.2      -- + this much of her Power
E.minionTimes = 2              -- minions and neutral monsters, camps and Parasite, take this many times the damage: wave clear (2026-12-28), and so that she may jungle [M 2027-01-01]
E.stun = 0.35                  -- seconds (DECIDED 2026-12-31, after 0.75, 0.5 and 0.25: many short stuns, not few long ones). Everyone but minions. 0 = none
E.reach = 5                    -- the cursor this close to a pillar's middle pops it, the nearest one (DECIDED "for now", was 3)
E.rockBursts = 5               -- the stones that fly out
E.rockBurstRadius = 3.2
-- the blast hits everyone inside the small blue ring: Q.blastRadius
-- ===============================

E.cooldown = { 0 }
E.interfaceType = nAbilityInterfaceType.TerrainPoint  -- not Position: that moves the point out of the wall
E.castType = nAbilityCastType.Target
E.controlsType = nAbilityControlsType.SmartCastOnly  -- one press, no aiming circle
E.cooldownType = nCooldownType.Manual
E.revealType = nAbilityRevealType.Always
E.descriptors = nBit.Or( nDescriptors.IsAoE, nDescriptors.IsPhysicalDamage )
E.hasteCoefficient = 0
E.shouldPursue = false
E.requiresAgent = false
E.allowsMovement = true
E.faceTargetOnCreate = false
E.icon = "Heroes/Sculptor/beryl/icons/beryl_e.dds"
E.darkIcon = "Heroes/Sculptor/beryl/icons/beryl_e_dark.dds"  -- mod.json, icons
E.localizedGroup = nUtil.SPID( "beryl" )
E.localizedName = nUtil.ToGUID( "0x4d5a000a" )
E.localizedDescription = nUtil.ToGUID( "0x4d5a000b" )
E.localizedShortDescription = nUtil.ToGUID( "0x4d5a000c" )
-- the big landing Muzzy liked and kept for this: Enforcer's leap (7.36 m) and Renzo's stones, both with their sound
-- Kahgen's stun: it takes its length from outside and respects stun resistance
E.stunMod = nUtil.SPID( "modifier_Raider_E_Stun" )
E.blastEffect = nUtil.GetAsset( "enforcer_default_e_aoe_ground_impact_effect.ServerEventDef" )
E.rockEffect = nUtil.GetAsset( "sculptor_earthShock_impact_effect.ServerEventDef" )
nAbility.RegisterAbility( "ability_Beryl_E_Explode" )

E[ nAbilityFns.TranslateToken ] = function( p )
  local e = ability_Beryl_E_Explode
  p.translatedToken = 0
  if p.token == "damage" then
    p.translatedToken = nAbility.GetRankedValue( e.damage, p.rank )
  elseif p.token == "addDamage" then
    p.translatedToken = nAttribute.GetAttributeValue( p.myObjectID, nAttributeType.Power ) * e.damageCoefficient
  elseif p.token == "stun" then
    p.translatedToken = e.stun
  elseif p.token == "minions" then
    p.translatedToken = e.minionTimes
  end
  return p.translatedToken
end

-- dark while none of her pillars stand (beryl_mine: modifier_Beryl_Q_Aim, on her own screen)
E[ nAbilityFns.GetIcon ] = function( p )
  local e = ability_Beryl_E_Explode
  return beryl_mine == 0 and e.darkIcon or e.icon
end

E.IsMinion = function( who )
  local kind = nGameObject.GetNPCType( who )
  return kind == nNPCType.MeleeMinion or kind == nNPCType.RangedMinion or kind == nNPCType.SuperMinion or kind == nNPCType.Follower
end

-- neutral monsters: the small ones of a camp, its big one (ObjectiveMedium), Parasite (ObjectiveMajor)
E.IsMonster = function( who )
  local kind = nGameObject.GetNPCType( who )
  return kind == nNPCType.Creep or kind == nNPCType.ObjectiveMinor or kind == nNPCType.ObjectiveMedium or kind == nNPCType.ObjectiveMajor
end

E.PillarAt = function( caster, spot )
  local best, far = nil, ability_Beryl_E_Explode.reach
  for _, pillar in ipairs( beryl_pillars ) do
    local dx, dy = spot.x - pillar.pos.x, spot.y - pillar.pos.y
    local this = math.sqrt( dx * dx + dy * dy )
    if pillar.caster == caster and not pillar.over and this <= far then best, far = pillar, this end
  end
  return best
end

E[ nAbilityFns.Tick ] = function( p )
  local e, q = ability_Beryl_E_Explode, ability_Beryl_Q_Pillar
  local pillar = e.PillarAt( p.myObjectID, p.targetPosition )
  if pillar == nil then return false end
  -- the game reads E.range once per match; this check follows a live edit of it too
  local me = nGameObject.GetPosition( p.myObjectID )
  local dx, dy = p.targetPosition.x - me.x, p.targetPosition.y - me.y
  if math.sqrt( dx * dx + dy * dy ) > e.range[ 1 ] + 0.5 then return false end
  if not nAbility.PayCooldownAndMana( false, true ) then return false end
  pillar.over, pillar.blown = true, true  -- the pillar clears itself away (modifier_Beryl_Q_Pillar), without flying off
  local at = pillar.pos
  local function play( effect, spot )
    nEffect.CreateEffect( false, effect, kObjIDNone, spot, kZeroVector, p.myObjectID, p.myTeam, 0, kObjIDNone, kZeroVector, 0 )
  end
  play( e.blastEffect, at )
  for i = 1, e.rockBursts do
    local turn = 2 * math.pi * i / e.rockBursts
    play( e.rockEffect, nVector.create( at.x + e.rockBurstRadius * math.cos( turn ), at.y + e.rockBurstRadius * math.sin( turn ), at.z ) )
  end
  local foes = nBit.Or( nTargetType.EnemyPlayers, nTargetType.EnemyNPCs )
  local blast = pillar.blast or q.blastRadius
  for _, who in ipairs( nObjectManager.GetObjectsInRadius( at, blast, nGetObjectsSortType.Distance, foes, p.myTeam,
      kObjIDNone, p.myObjectID, e.descriptors, 0 ) ) do if q.Inside( at, who, blast ) then
    local times = ( e.IsMinion( who ) or e.IsMonster( who ) ) and e.minionTimes or 1
    nGameObject.TakeDamage( p.snapshot, who, nAbility.GetRankedValue( e.damage, p.rank ) * times, e.damageCoefficient * times, e.descriptors, kZeroVector )
    if e.stun > 0 and not e.IsMinion( who ) then
      local params = nTable.CreateTable()
      nTable.SetTableValue( params, "duration", e.stun )
      nModifier.RequestModifier( who, p.myObjectID, e.stunMod, p.snapshot, p.rank, kZeroVector, params )
    end
  end end
end
