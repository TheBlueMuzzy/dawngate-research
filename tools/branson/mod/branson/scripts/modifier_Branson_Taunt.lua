-- Taunted by Branson: the target walks up to him and hits him with basic attacks, nothing else.
modifier_Branson_Taunt = nAbility.create()
local T = modifier_Branson_Taunt
T.duration = { 1 }
T.activationType = nActivationType.Unique
T.deactivationType = nBit.Or( nDeactivationType.OnDuration, nDeactivationType.OnAgentDeath )
T.descriptors = nDescriptors.IsDebuff
T.icon = "Heroes/Sculptor/shared/ui/textures/sculptor_w_active_full.dds"
T.localizedGroup = nUtil.SPID( "branson" )
T.localizedName = nUtil.ToGUID( "0x4d5b0010" )
T.localizedDescription = nUtil.ToGUID( "0x4d5b0011" )
nAbility.RegisterAbility( "modifier_Branson_Taunt" )
T[ nAbilityFns.Activate ] = function( p )
  local less = nAttribute.GetAttributeValue( p.myObjectID, nAttributeType.CrowdControlDurationDecrease ) or 0
  nModifier.SetDuration( kObjIDNone, ( p.duration or 1 ) * ( 1 - less ) )
  nAttribute.AddAttributeModifier( p.myObjectID, nAttributeType.Silence, 1, nAttributeOp.kAdd )
end
T[ nAbilityFns.Tick ] = function( p )
  local basic = nAbility.GetAbilityGUIDFromSlot( p.myObjectID, nAbilitySlot.Basic, nAbilityGUIDLookupType.Current )
  while nGameObject.IsAlive( p.myCasterID ) do
    nGameObject.TauntObject( p.myObjectID, p.myCasterID )
    nThread.WaitForXSeconds( 0.1, kObjIDNone )
  end
end
