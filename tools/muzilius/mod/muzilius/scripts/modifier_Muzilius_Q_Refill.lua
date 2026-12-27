-- The clock on the buff bar until the next pillar is ready. Only a picture: the passive does the refilling.
modifier_Muzilius_Q_Refill = nAbility.create()
local R = modifier_Muzilius_Q_Refill
R.activationType = nActivationType.Unique
R.duration = { 0 }
R.deactivationType = nBit.Or( nDeactivationType.OnDuration, nDeactivationType.OnAgentDeath )
R.descriptors = nDescriptors.IsBuff
R.icon = "Heroes/SnowQueen/shared/ui/textures/SnowQueen_w_active_full.dds"
R.localizedGroup = nUtil.SPID( "muzilius" )
R.localizedName = nUtil.ToGUID( "0x4d5a0006" )
R.localizedDescription = nUtil.ToGUID( "0x4d5a0007" )
nAbility.RegisterAbility( "modifier_Muzilius_Q_Refill" )
R[ nAbilityFns.Activate ] = function( p )
  nModifier.SetDuration( kObjIDNone, p.givenDuration )
end
R[ nAbilityFns.Tick ] = function( p )
  nThread.WaitForever()
end
