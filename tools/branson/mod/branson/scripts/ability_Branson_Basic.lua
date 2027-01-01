-- Branson's basic attack: Raina's overhead slam with the shield he isn't holding, with Basko's numbers.
ability_Branson_Basic = nAbility.create()
local B = ability_Branson_Basic
B.damage = { 59 }              -- + 2.4 per level (mod.json)
B.damageCoefficient = 1
B.fullCharge = 0.3             -- + this much of all of it at 100 charge, even steps between; nothing less at 0 [M 2027-01-01: "my autos deal more damage based on how much charge I have"]
B.cooldown = { 1.5 }
B.hasteCoefficient = 0.5
B.range = { 3.83 }
B.timeToHit = 0.2              -- when the shield comes down
B.timeToEffect = 0.1
B.timetorelease = 0
B.descriptors = nBit.Or( nDescriptors.IsMelee, nDescriptors.IsBasic, nDescriptors.IsPhysicalDamage )
B.interfaceType = nAbilityInterfaceType.Targeted
B.selfInterruptible = true
B.requiresAgent = true
B.shouldPursue = true
B.revealType = nAbilityRevealType.Always
B.cooldownType = nCooldownType.Manual
B.targetType = nBit.Or( nTargetType.EnemyPlayers, nTargetType.EnemyNPCs, nTargetType.EnemyStructures )
B.hitEffect = nUtil.GetAsset( "sculptor_basic_impact_effect.ServerEventDef" )
nAbility.RegisterAbility( "ability_Branson_Basic" )

-- his shields are busy: W held, the ult, Q circling [M] and on its way down. AutoAttackDisabled (the passive) only stops the attacks he starts by himself, not a click on an enemy
B.Busy = function( s )
  return s.bulwark ~= nil or s.spin ~= nil or s.twirl ~= nil or ( s.shield ~= nil and s.shield.phase == "out" )
end
B[ nAbilityFns.CanUse ] = function( p )
  local B = ability_Branson_Basic
  local s = branson and branson[ tostring( p.myObjectID ) ]
  return s == nil or not B.Busy( s )
end
B[ nAbilityFns.Tick ] = function( p )
  local b = ability_Branson_Basic
  nGameObject.SetAnimationState( p.myObjectID, modifier_Branson_Passive.SlamMove( p.myObjectID ) )
  nThread.WaitUntilTime( b.timeToHit, p.snapshot )
  local s = branson and branson[ tostring( p.myObjectID ) ]
  if s ~= nil and b.Busy( s ) then return false end       -- begun just before: it doesn't land
  if not nAbility.PayCooldownAndMana( true, true ) then return false end
  local times = s ~= nil and 1 + b.fullCharge * s.charge / modifier_Branson_Passive.most or 1
  nMelee.HitTarget( p.myObjectID, p.myTargetID, p.myTeam, p.snapshot, nAbility.GetRankedValue( b.damage, p.rank ) * times, b.damageCoefficient * times,
    b.descriptors, kNullAsset, nil, p.rank, true )
  nEffect.CreateEffect( false, b.hitEffect, p.myTargetID, kZeroVector, nGameObject.GetFacing( p.myObjectID ), p.myObjectID, p.myTeam, 0,
    kObjIDNone, kZeroVector, 0 )
  nThread.WaitUntilTime( b.timetorelease, p.snapshot )
end
