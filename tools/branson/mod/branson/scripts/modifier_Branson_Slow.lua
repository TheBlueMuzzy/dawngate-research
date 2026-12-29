-- Slowed by the shot of his loaded Sentinel (as the game's own modifier_Weaver_E_Slow)
modifier_Branson_Slow = nAbility.create()
local X = modifier_Branson_Slow
X.duration = { 1 }              -- the real one comes with the request (modifier_Branson_Passive, answer)
X.activationType = nActivationType.Unique
X.deactivationType = nBit.Or( nDeactivationType.OnDuration, nDeactivationType.OnAgentDeath )
X.descriptors = nDescriptors.IsDebuff
X.debuffDescriptors = nDebuffDescriptors.IsSlow
X.modifierPriority = nModifierPriorities.Slowed
X.icon = "Heroes/Sculptor/branson/icons/branson_w_sentinel.dds"
X.localizedGroup = nUtil.SPID( "branson" )
X.localizedName = nUtil.ToGUID( "0x4d5b0017" )
X.localizedDescription = nUtil.ToGUID( "0x4d5b0018" )
X.statusFootEffect = nUtil.GetAsset( "status_slowed.ServerEventDef" )
nAbility.RegisterAbility( "modifier_Branson_Slow" )
X[ nAbilityFns.Activate ] = function( p )
  local less = nAttribute.GetAttributeValue( p.myObjectID, nAttributeType.CrowdControlDurationDecrease ) or 0
  nModifier.SetDuration( kObjIDNone, ( p.duration or 1 ) * ( 1 - less ) )
  nAttribute.AddAttributeModifier( p.myObjectID, nAttributeType.MovementSpeedPercentDecrease, p.much or 0.3, nAttributeOp.kMultiplyAdd )
end
X[ nAbilityFns.Tick ] = function( p )
  nThread.WaitForever()
end
