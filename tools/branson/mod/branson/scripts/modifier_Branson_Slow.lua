-- Slowed by Branson's E. Built as the game's own slows (Raina's E), so whatever weakens or shortens a slow works on it.
-- How much and how long: ability_Branson_E_Pull (slow, slowCharged, slowLong); modifier_Branson_Passive.Smash puts it on.
modifier_Branson_Slow = nAbility.create()
local L = modifier_Branson_Slow
L.duration = { 1.5 }
L.activationType = nActivationType.Unique
L.deactivationType = nBit.Or( nDeactivationType.OnDuration, nDeactivationType.OnAgentDeath )
L.descriptors = nDescriptors.IsDebuff
L.debuffDescriptors = nDebuffDescriptors.IsSlow
L.modifierPriority = nModifierPriorities.Slowed
L.statusFootEffect = nUtil.GetAsset( "status_slowed.ServerEventDef" )
L.icon = "Heroes/Sculptor/branson/icons/branson_e.dds"
L.localizedGroup = nUtil.SPID( "branson" )
L.localizedName = nUtil.ToGUID( "0x4d5b0017" )
L.localizedDescription = nUtil.ToGUID( "0x4d5b0018" )
nAbility.RegisterAbility( "modifier_Branson_Slow" )
L[ nAbilityFns.Tick ] = function( p )
  nAttribute.AddAttributeModifier( p.myObjectID, nAttributeType.MovementSpeedPercentDecrease, p.slower or 0, nAttributeOp.kMultiplyAdd )
  nThread.WaitForever()
end
