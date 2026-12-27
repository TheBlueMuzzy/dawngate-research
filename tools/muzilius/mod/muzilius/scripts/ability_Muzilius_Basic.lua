-- Muzilius's basic attack: Renzo's swing and look with the numbers every tank in the game shares, without Renzo's passive.
ability_Muzilius_Basic = nAbility.create()
local B = ability_Muzilius_Basic
B.damage = { 61 }              -- Kel, Kahgen, Flin and Raina; + 2.85 per level (mod.json)
B.damageCoefficient = 0.8
B.cooldown = { 1.5 }
B.hasteCoefficient = 0.5       -- how much Haste speeds it up: the tanks' number (Renzo 0.3)
B.range = { 3.83 }
B.timeToHit = 0.05             -- belongs to Renzo's swing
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
B.animationstate = nUtil.SPID( "sculptor_basic_attack" )
B.hitEffect = nUtil.GetAsset( "sculptor_basic_impact_effect.ServerEventDef" )
B.fistsMod = nUtil.SPID( "modifier_Sculptor_Basic_Effect" )  -- the look of his fists
nAbility.RegisterAbility( "ability_Muzilius_Basic" )

B[ nAbilityFns.Tick ] = function( p )
  local b = ability_Muzilius_Basic
  nGameObject.SetAnimationState( p.myObjectID, b.animationstate )
  nThread.WaitUntilTime( b.timeToEffect, p.snapshot )
  if nModifier.AgentHasModifierMatchingGUID( p.myObjectID, b.fistsMod ) then
    nModifier.ResetDuration( nModifier.GetFirstModifierByGUID( p.myObjectID, b.fistsMod ) )
  else
    nModifier.RequestModifier( p.myObjectID, p.myObjectID, b.fistsMod, p.snapshot, p.rank, kZeroVector, nil )
  end
  nThread.WaitUntilTime( b.timeToHit, p.snapshot )
  if not nAbility.PayCooldownAndMana( true, true ) then return false end
  nMelee.HitTarget( p.myObjectID, p.myTargetID, p.myTeam, p.snapshot, nAbility.GetRankedValue( b.damage, p.rank ), b.damageCoefficient,
    b.descriptors, kNullAsset, nil, p.rank, true )
  nEffect.CreateEffect( false, b.hitEffect, p.myTargetID, kZeroVector, nGameObject.GetFacing( p.myObjectID ), p.myObjectID, p.myTeam, 0,
    kObjIDNone, kZeroVector, 0 )
  nThread.WaitUntilTime( b.timetorelease, p.snapshot )
end
