-- Muzilius E: one press blows up the pillar under the cursor. No cooldown: the aim is the price (DECIDED).
require( "Abilities!ability_Muzilius_Q_Pillar.lua" )
require( "Modifiers!modifier_Muzilius_Q_Pillar.lua" )
ability_Muzilius_E_Explode = nAbility.create()
local E = ability_Muzilius_E_Explode

-- ===== values to play with =====
E.range = { 29.4 }             -- how far away the pillar may be
E.damage = { 40, 60, 80, 100, 120 }
E.damageCoefficient = 0.25     -- + this much of his Power
E.reach = 3                    -- the cursor counts as ON a pillar this close to its middle (the crystal is 2.25 wide)
E.againTime = 3                -- hit by another blast within these seconds ...
E.againShare = 0.5             -- ... an enemy takes this share of it
E.rockBursts = 5               -- the stones that fly out
E.rockBurstRadius = 3.2
-- the blast hits everyone inside the ring you see: Q.auraRadius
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
E.icon = "Heroes/Sculptor/shared/ui/textures/sculptor_e_active_full.dds"
E.localizedGroup = nUtil.SPID( "muzilius" )
E.localizedName = nUtil.ToGUID( "0x4d5a000a" )
E.localizedDescription = nUtil.ToGUID( "0x4d5a000b" )
E.localizedShortDescription = nUtil.ToGUID( "0x4d5a000c" )
-- the big landing he liked and kept for this: Enforcer's leap (7.36 m) and Renzo's stones, both with their sound
E.blastEffect = nUtil.GetAsset( "enforcer_default_e_aoe_ground_impact_effect.ServerEventDef" )
E.rockEffect = nUtil.GetAsset( "sculptor_earthShock_impact_effect.ServerEventDef" )
nAbility.RegisterAbility( "ability_Muzilius_E_Explode" )

E[ nAbilityFns.TranslateToken ] = function( p )
  local e = ability_Muzilius_E_Explode
  p.translatedToken = 0
  if p.token == "damage" then
    p.translatedToken = nAbility.GetRankedValue( e.damage, p.rank )
  elseif p.token == "addDamage" then
    p.translatedToken = nAttribute.GetAttributeValue( p.myObjectID, nAttributeType.Power ) * e.damageCoefficient
  elseif p.token == "again" then
    p.translatedToken = e.againShare * 100
  end
  return p.translatedToken
end

-- when each enemy was last hit by a blast of his
muzilius_blasted = muzilius_blasted or {}

E.PillarAt = function( caster, spot )
  local best, far = nil, ability_Muzilius_E_Explode.reach
  for _, pillar in ipairs( muzilius_pillars ) do
    local dx, dy = spot.x - pillar.pos.x, spot.y - pillar.pos.y
    local this = math.sqrt( dx * dx + dy * dy )
    if pillar.caster == caster and not pillar.over and this <= far then best, far = pillar, this end
  end
  return best
end

E[ nAbilityFns.Tick ] = function( p )
  local e, q = ability_Muzilius_E_Explode, ability_Muzilius_Q_Pillar
  local pillar = e.PillarAt( p.myObjectID, p.targetPosition )
  if pillar == nil then return false end
  if not nAbility.PayCooldownAndMana( false, true ) then return false end
  pillar.over = true  -- the pillar clears itself away (modifier_Muzilius_Q_Pillar)
  local at, t = pillar.pos, nGameSimulator.GetGameTime()
  local function play( effect, spot )
    nEffect.CreateEffect( false, effect, kObjIDNone, spot, kZeroVector, p.myObjectID, p.myTeam, 0, kObjIDNone, kZeroVector, 0 )
  end
  play( e.blastEffect, at )
  for i = 1, e.rockBursts do
    local turn = 2 * math.pi * i / e.rockBursts
    play( e.rockEffect, nVector.create( at.x + e.rockBurstRadius * math.cos( turn ), at.y + e.rockBurstRadius * math.sin( turn ), at.z ) )
  end
  local foes = nBit.Or( nTargetType.EnemyPlayers, nTargetType.EnemyNPCs )
  for _, who in ipairs( nObjectManager.GetObjectsInRadius( at, q.auraRadius, nGetObjectsSortType.Distance, foes, p.myTeam,
      kObjIDNone, p.myObjectID, e.descriptors, 0 ) ) do
    local key = tostring( p.myObjectID ) .. tostring( who )
    local last = muzilius_blasted[ key ]
    local share = ( last ~= nil and t - last < e.againTime ) and e.againShare or 1
    muzilius_blasted[ key ] = t
    nGameObject.TakeDamage( p.snapshot, who, nAbility.GetRankedValue( e.damage, p.rank ) * share, e.damageCoefficient * share, e.descriptors, kZeroVector )
  end
end
