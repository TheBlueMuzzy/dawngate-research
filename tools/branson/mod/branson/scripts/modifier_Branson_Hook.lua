-- Hooked by one of Branson's shields: the target hangs on what the shield flies on, so the two can't come apart
-- (AttachObject, as Tilly's rider hangs on Bogg). Kahgen's jump did it before: it began a moment after the shield left.
modifier_Branson_Hook = nAbility.create()
local H = modifier_Branson_Hook
H.duration = { 0 }                   -- it ends when it is let go
H.descriptors = nBit.Or( nDescriptors.IsDebuff, nDescriptors.IsHighMobility )
H.debuffDescriptors = nBit.Or( nDebuffDescriptors.IsStun, nDebuffDescriptors.IgnoreCrowdControlDurationDecrease )
H.requiresAgent = true
H.deactivateOnInterrupt = true
H.finishOnDeath = true
H.modifierPriority = nModifierPriorities.Knockedback
H.statusIdleAnimation = nUtil.SPID( "flail" )
H.statusMoveAnimation = nUtil.SPID( "flail" )
H.icon = "Heroes/Sculptor/branson/icons/branson_q_back.dds"
H.localizedGroup = nUtil.SPID( "branson" )
H.localizedName = nUtil.ToGUID( "0x4d5b0012" )
H.localizedDescription = nUtil.ToGUID( "0x4d5b0013" )
nAbility.RegisterAbility( "modifier_Branson_Hook" )
-- branson[ caster ].hooks[ target ]: what it hangs on, where, and for how long (modifier_Branson_Passive.Hook)
H[ nAbilityFns.Activate ] = function( p )
  local s = branson and branson[ tostring( p.myCasterID ) ]
  p.pull = s and s.hooks and s.hooks[ tostring( p.myObjectID ) ]
  if p.pull == nil then return end
  s.hooks[ tostring( p.myObjectID ) ] = nil
  local pull = p.pull
  nLocomotion.Stop( p.myObjectID )
  if nObjectManager.IsValidObject( pull.on ) then
    nLocomotion.AttachObject( p.myObjectID, pull.on, nVector.create( pull.x, pull.y, pull.z ), false, false, pull.ease, false )
    p.hangs = true
  end
end
H[ nAbilityFns.Tick ] = function( p )
  if p.pull ~= nil then
    nThread.WaitForXSeconds( p.pull.long, kObjIDNone )
    p.there = true                       -- all the way, not broken off
  end
end
H[ nAbilityFns.Deactivate ] = function( p )
  if not p.hangs or not nObjectManager.IsValidObject( p.myObjectID ) then return end
  nLocomotion.DetachObject( p.myObjectID )
  local at = p.there and p.pull.stop or nGameObject.GetPosition( p.myObjectID )          -- never left inside a wall
  local found, free = nLocomotion.GetClosestPosition( p.myObjectID, at )
  nLocomotion.TeleportToPositionAndFacing( p.myObjectID, found and free or at, nGameObject.GetFacing( p.myObjectID ) )
  nLocomotion.Stop( p.myObjectID )
end
