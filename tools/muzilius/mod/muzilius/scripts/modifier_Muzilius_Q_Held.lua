-- How many pillars he holds ready: the number on this icon. ability_Muzilius_Q_Pillar takes one, the passive refills.
modifier_Muzilius_Q_Held = nAbility.create()
local H = modifier_Muzilius_Q_Held
H.activationType = nActivationType.Stacks
H.duration = { 0 }
H.deactivationType = nDeactivationType.OnAgentDestroyed
H.maxStackCount = { 5, 5, 5, 5, 5 }  -- only a ceiling: Q.held is the limit, the passive keeps to it
H.descriptors = nDescriptors.IsBuff
H.icon = "Heroes/SnowQueen/shared/ui/textures/SnowQueen_w_active_full.dds"
H.localizedGroup = nUtil.SPID( "muzilius" )
H.localizedName = nUtil.ToGUID( "0x4d5a0004" )
H.localizedDescription = nUtil.ToGUID( "0x4d5a0005" )
nAbility.RegisterAbility( "modifier_Muzilius_Q_Held" )
H[ nAbilityFns.Tick ] = function( p )
  nThread.WaitForever()
end
H[ nAbilityFns.OnStackModifier ] = function( p )
  p.count = nModifier.GetStackCount( kObjIDNone )
  if p.count < p.desiredStackCount then
    nModifier.IncrementStackCount( kObjIDNone )
  elseif p.desiredStackCount < p.count and p.desiredStackCount > 0 then
    nModifier.DecrementStackCount( kObjIDNone )
  else
    return false
  end
  return true
end
