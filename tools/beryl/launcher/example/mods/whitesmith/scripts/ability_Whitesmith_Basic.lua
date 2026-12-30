-- Whitesmith's basic attack: one hit, 60 damage and all of its Power. The smallest ability script that works.
ability_Whitesmith_Basic = nAbility.create()
local B = ability_Whitesmith_Basic
B.damage = { 60 }
B.damageCoefficient = 1
B.cooldown = { 1.5 }
B.hasteCoefficient = 0.5
B.range = { 3.83 }
B.timeToHit = 0.2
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
nAbility.RegisterAbility( "ability_Whitesmith_Basic" )

B[ nAbilityFns.Tick ] = function( p )
  local b = ability_Whitesmith_Basic
  nThread.WaitUntilTime( b.timeToHit, p.snapshot )
  if not nAbility.PayCooldownAndMana( true, true ) then return false end
  nMelee.HitTarget( p.myObjectID, p.myTargetID, p.myTeam, p.snapshot, nAbility.GetRankedValue( b.damage, p.rank ), b.damageCoefficient,
    b.descriptors, kNullAsset, nil, p.rank, true )
end
