-- Silenced by the shot of his loaded Sanctum (as the game's own modifier_Desecrator_Passive_Silence)
modifier_Branson_Silence = nAbility.create()
local X = modifier_Branson_Silence
X.duration = { 1 }              -- the real one comes with the request (modifier_Branson_Passive, answer)
X.activationType = nActivationType.Unique
X.deactivationType = nBit.Or( nDeactivationType.OnDuration, nDeactivationType.OnAgentDeath )
X.descriptors = nDescriptors.IsDebuff
X.debuffDescriptors = nDebuffDescriptors.IsSilence
X.icon = "Heroes/Sculptor/branson/icons/branson_w_sanctum.dds"
X.localizedGroup = nUtil.SPID( "branson" )
X.localizedName = nUtil.ToGUID( "0x4d5b0019" )
X.localizedDescription = nUtil.ToGUID( "0x4d5b001a" )
X.statusHeadEffect = nUtil.GetAsset( "status_silenced.ServerEventDef" )
nAbility.RegisterAbility( "modifier_Branson_Silence" )
X[ nAbilityFns.Activate ] = function( p )
  local less = nAttribute.GetAttributeValue( p.myObjectID, nAttributeType.CrowdControlDurationDecrease ) or 0
  nModifier.SetDuration( kObjIDNone, ( p.duration or 1 ) * ( 1 - less ) )
  nAttribute.AddAttributeModifier( p.myObjectID, nAttributeType.Silence, 1, nAttributeOp.kAdd )
end
X[ nAbilityFns.Tick ] = function( p )
  nThread.WaitForever()
end
