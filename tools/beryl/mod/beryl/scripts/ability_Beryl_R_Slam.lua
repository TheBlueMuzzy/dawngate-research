-- Beryl R: all her standing pillars leave the ground and slam down in an even ring around the cursor.
-- The pillars themselves are modifier_Beryl_Q_Pillar again (with "air"); the numbers to play with are here.
require( "Abilities!ability_Beryl_Q_Pillar.lua" )
require( "Modifiers!modifier_Beryl_Q_Pillar.lua" )
ability_Beryl_R_Slam = nAbility.create()
local R = ability_Beryl_R_Slam

-- ===== values to play with =====
R.range = { 20.6, 20.6, 20.6 } -- how far away the middle may be: the same as Q
R.damage = { 150, 250, 350 }   -- once per enemy, however many pillars hit
R.damageCoefficient = 0.7      -- + this much of her Power
R.cooldown = { 130, 120, 110 }
R.ring = 8.8                   -- the pillars land this far from the cursor; a single one lands on it
R.air = 0.75                   -- seconds from the warning rings to the slam
R.circle = 14                  -- every pillar's big ring, the aura, for a while: whole metres, 5 to 14
R.blast = 10                   -- and the small blue one: the slam hits everyone inside it, a Shatter too
R.time = 6                     -- for this many seconds after the slam
R.stronger = 1.3               -- every pillar's aura in that time, 1 = as always
R.healStronger = { 2, 2.5, 3 } -- but this for healing, by R's rank: five Heal pillars surprise, a coordinated team still gets through (DECIDED 2026-12-31;
                               -- late, five of them: about 270 Health a second. Three enemies deal about 230, at their hardest 340 to 520: sim/focus.py, ultheal.py)
R.slamSize = 100               -- the landing's dust, in %: 40, 60, 80 or 100
-- ===============================

R.radius = { R.ring + R.blast }
R.interfaceType = nAbilityInterfaceType.TerrainPoint
R.castType = nAbilityCastType.Circle
R.cooldownType = nCooldownType.Manual
R.revealType = nAbilityRevealType.Always
R.descriptors = nBit.Or( nDescriptors.IsAoE, nDescriptors.IsPhysicalDamage )
R.hasteCoefficient = 0.5  -- the tanks' number
R.shouldPursue = true
R.requiresAgent = false
R.allowsMovement = true
R.faceTargetOnCreate = false
R.animationState = nUtil.SPID( "sculptor_r_attack" )
R.icon = "Heroes/Sculptor/beryl/icons/beryl_r.dds"
R.darkIcon = "Heroes/Sculptor/beryl/icons/beryl_r_dark.dds"  -- mod.json, icons
R.localizedGroup = nUtil.SPID( "beryl" )
R.localizedName = nUtil.ToGUID( "0x4d5a000d" )
R.localizedDescription = nUtil.ToGUID( "0x4d5a000e" )
R.localizedShortDescription = nUtil.ToGUID( "0x4d5a000f" )
R.me = nUtil.SPID( "ability_Beryl_R_Slam" )
R.qAbility = nUtil.SPID( "ability_Beryl_Q_Pillar" )
R.slamEffect = nUtil.GetAsset( "enforcer_default_e_aoe_ground_impact_effect.ServerEventDef" )  -- the big one, with its sound: once, in the middle
nAbility.RegisterAbility( "ability_Beryl_R_Slam" )

R.HealStronger = function( caster )
  local r = ability_Beryl_R_Slam
  return r.healStronger[ math.max( 1, math.min( #r.healStronger, nAbility.GetAbilityRank( caster, r.me ) or 1 ) ) ]
end

R[ nAbilityFns.TranslateToken ] = function( p )
  local r = ability_Beryl_R_Slam
  p.translatedToken = 0
  if p.token == "damage" then
    p.translatedToken = nAbility.GetRankedValue( r.damage, p.rank )
  elseif p.token == "addDamage" then
    p.translatedToken = nAttribute.GetAttributeValue( p.myObjectID, nAttributeType.Power ) * r.damageCoefficient
  elseif p.token == "time" then
    p.translatedToken = r.time
  elseif p.token == "stronger" then
    p.translatedToken = ( r.stronger - 1 ) * 100
  elseif p.token == "healStronger" then
    p.translatedToken = ( nAbility.GetRankedValue( r.healStronger, p.rank ) - 1 ) * 100
  end
  return p.translatedToken
end
-- dark while none of her pillars stand (beryl_mine: modifier_Beryl_Q_Aim, on her own screen)
R[ nAbilityFns.GetIcon ] = function( p )
  local r = ability_Beryl_R_Slam
  return beryl_mine == 0 and r.darkIcon or r.icon
end

-- the spots: an even ring, the first one straight ahead of her
R.Spots = function( middle, from, count )
  if count == 1 then return { middle } end
  local r, spots = ability_Beryl_R_Slam, {}
  local ahead = math.atan2( middle.y - from.y, middle.x - from.x )
  for i = 1, count do
    local turn = ahead + 2 * math.pi * ( i - 1 ) / count
    spots[ i ] = nVector.create( middle.x + r.ring * math.cos( turn ), middle.y + r.ring * math.sin( turn ), middle.z )
  end
  return spots
end

R[ nAbilityFns.Tick ] = function( p )
  local r = ability_Beryl_R_Slam
  local me, mine = p.myObjectID, {}
  for _, pillar in ipairs( beryl_pillars ) do
    if pillar.caster == me and not pillar.over then mine[ #mine + 1 ] = pillar end
  end
  if #mine == 0 then return false end
  if not nAbility.PayCooldownAndMana( false, true ) then return false end
  nGameObject.SetAnimationState( me, r.animationState )
  local middle = p.targetPosition
  local spots = r.Spots( middle, nGameObject.GetPosition( me ), #mine )
  for _, pillar in ipairs( mine ) do pillar.over = true end  -- they clear themselves away
  beryl_big[ tostring( me ) ] = { circle = r.circle, blast = r.blast, stronger = r.stronger, till = nGameSimulator.GetGameTime() + r.air + r.time }
  local qRank = math.max( 1, nAbility.GetAbilityRank( me, r.qAbility ) or 1 )
  for i, spot in ipairs( spots ) do
    local params = nTable.CreateTable()
    nTable.SetTableValue( params, "pillarPosition", spot )
    nTable.SetTableValue( params, "air", r.air )
    nTable.SetTableValue( params, "stance", mine[ i ].stance or 1 )  -- they keep their auras
    nTable.SetTableValue( params, "key", mine[ i ].key )
    nModifier.RequestModifier( me, me, ability_Beryl_Q_Pillar.pillarMod, p.snapshot, qRank, kZeroVector, params )
  end
  nThread.WaitForXSeconds( r.air, kObjIDNone )
  nEffect.CreateEffect( false, r.slamEffect, kObjIDNone, middle, kZeroVector, me, p.myTeam, 0, kObjIDNone, kZeroVector, 0 )
  local foes, hit = nBit.Or( nTargetType.EnemyPlayers, nTargetType.EnemyNPCs ), {}
  for _, spot in ipairs( spots ) do
    for _, who in ipairs( nObjectManager.GetObjectsInRadius( spot, r.blast, nGetObjectsSortType.Distance, foes, p.myTeam,
        kObjIDNone, me, r.descriptors, 0 ) ) do
      if not hit[ tostring( who ) ] and ability_Beryl_Q_Pillar.Inside( spot, who, r.blast ) then
        hit[ tostring( who ) ] = true
        nGameObject.TakeDamage( p.snapshot, who, nAbility.GetRankedValue( r.damage, p.rank ), r.damageCoefficient, r.descriptors, kZeroVector )
      end
    end
  end
end
