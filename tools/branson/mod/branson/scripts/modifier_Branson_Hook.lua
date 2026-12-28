-- Hooked by one of Branson's shields: Kahgen's pull (modifier_Raider_R_Pull). The target flies to HIM, wherever he goes meanwhile,
-- not to a spot on the ground, and the jump starts the moment it is hooked.
modifier_Branson_Hook = nAbility.create()
local H = modifier_Branson_Hook
H.duration = { 0 }                   -- it ends on landing
H.lift = { 1, 2 }                    -- how high the arc goes, least and most
H.descriptors = nBit.Or( nDescriptors.IsDebuff, nDescriptors.IsHighMobility )
H.debuffDescriptors = nBit.Or( nDebuffDescriptors.IsStun, nDebuffDescriptors.IgnoreCrowdControlDurationDecrease )
H.requiresAgent = true
H.deactivateOnInterrupt = true
H.finishOnDeath = true
H.modifierPriority = nModifierPriorities.Knockedback
H.statusIdleAnimation = nUtil.SPID( "flail" )
H.statusMoveAnimation = nUtil.SPID( "flail" )
H.icon = "Heroes/Sculptor/shared/ui/textures/sculptor_q_active_full.dds"
H.localizedGroup = nUtil.SPID( "branson" )
H.localizedName = nUtil.ToGUID( "0x4d5b0012" )
H.localizedDescription = nUtil.ToGUID( "0x4d5b0013" )
nAbility.RegisterAbility( "modifier_Branson_Hook" )
H[ nAbilityFns.Activate ] = function( p )
  local h = modifier_Branson_Hook
  local me, him = nGameObject.GetGroundPosition( p.myObjectID ), nGameObject.GetGroundPosition( p.myCasterID )
  local far = nVector.distance( me, him )
  local stop = ability_Branson_Q_Slam.dropAt
  nLocomotion.JumpToTargetObject( p.myObjectID, p.myCasterID, stop, 0, math.max( 0.1, ( far - stop ) / ( p.speed or 75 ) ), nVector.direction( me, him ),
    h.lift[ 1 ], h.lift[ 2 ], far / 2, true, h.debuffDescriptors, 12, him )
end
H[ nAbilityFns.Tick ] = function( p )
  nThread.WaitForJumpComplete( p.myObjectID )
end
H[ nAbilityFns.Deactivate ] = function( p )
  nLocomotion.Stop( p.myObjectID )
end
