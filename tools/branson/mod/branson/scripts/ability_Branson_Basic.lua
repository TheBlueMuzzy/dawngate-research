-- Branson's basic attack: Raina's overhead slam with the shield he isn't holding, with the numbers every tank in the game shares.
ability_Branson_Basic = nAbility.create()
local B = ability_Branson_Basic
B.damage = { 61 }              -- + 2.85 per level (mod.json)
B.damageCoefficient = 0.8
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

B[ nAbilityFns.CanUse ] = function( p )
  local s = branson and branson[ tostring( p.myObjectID ) ]
  return s == nil or ( s.bulwark == nil and s.spin == nil )  -- both shields are busy
end
B[ nAbilityFns.Tick ] = function( p )
  local b = ability_Branson_Basic
  nGameObject.SetAnimationState( p.myObjectID, modifier_Branson_Passive.SlamMove( p.myObjectID ) )
  nThread.WaitUntilTime( b.timeToHit, p.snapshot )
  if not nAbility.PayCooldownAndMana( true, true ) then return false end
  nMelee.HitTarget( p.myObjectID, p.myTargetID, p.myTeam, p.snapshot, nAbility.GetRankedValue( b.damage, p.rank ), b.damageCoefficient,
    b.descriptors, kNullAsset, nil, p.rank, true )
  nEffect.CreateEffect( false, b.hitEffect, p.myTargetID, kZeroVector, nGameObject.GetFacing( p.myObjectID ), p.myObjectID, p.myTeam, 0,
    kObjIDNone, kZeroVector, 0 )
  nThread.WaitUntilTime( b.timetorelease, p.snapshot )
end
