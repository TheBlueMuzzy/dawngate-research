-- Hooked by one of Branson's shields: the target flies to the point it is told. Its own modifier has to do the jump, or nothing moves.
modifier_Branson_Hook = nAbility.create()
local H = modifier_Branson_Hook
H.duration = { 0.6 }                 -- the most; it ends on landing
H.height = 0.6
H.activationType = nActivationType.Unique
H.deactivationType = nBit.Or( nDeactivationType.OnDuration, nDeactivationType.OnAgentDeath )
H.descriptors = nDescriptors.IsDebuff
H.debuffDescriptors = nDebuffDescriptors.IsKnockback
H.requiresAgent = true
H.useModifierPriority = true
H.modifierPriority = nModifierPriorities.Knockedback
H.icon = "Heroes/Sculptor/shared/ui/textures/sculptor_q_active_full.dds"
H.localizedGroup = nUtil.SPID( "branson" )
H.localizedName = nUtil.ToGUID( "0x4d5b0012" )
H.localizedDescription = nUtil.ToGUID( "0x4d5b0013" )
nAbility.RegisterAbility( "modifier_Branson_Hook" )
H[ nAbilityFns.Tick ] = function( p )
  local me = nGameObject.GetPosition( p.myObjectID )
  local to = nVector.create( p.x, p.y, p.z )
  local dx, dy = to.x - me.x, to.y - me.y
  local far = math.max( 0.1, math.sqrt( dx * dx + dy * dy ) )
  nLocomotion.JumpToPoint( p.myObjectID, to, p.time, nVector.create( dx / far, dy / far, 0 ), 0, modifier_Branson_Hook.height, far / 2, false, true, 0, nJumpPriority.Normal )
  nThread.WaitForXSeconds( p.time, kObjIDNone )
end
