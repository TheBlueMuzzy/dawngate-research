-- Aiming, on his own screen: near a standing pillar the next one snaps to a fixed distance, so a gap always stays
-- (DECIDED: "i can't full trap someone"). Sakari's rule and pictures, written again for him.
modifier_Muzilius_Q_Aim = nAbility.create()
local A = modifier_Muzilius_Q_Aim
A.deactivationType = nDeactivationType.OnAgentDestroyed
A.activationType = nActivationType.Unique
A.apart = 7.4        -- middle to middle
A.snapsWithin = 11   -- the cursor this close to a pillar = it snaps
A.object = nUtil.GetAsset( "LuaJobObjectWithGraphicsClientOnly.Noun" )
A.effect = nUtil.GetAsset( "SnowQueen_W_forcefield_feedback_effect.ServerEventDef" )
A.badSpotEffect = nUtil.GetAsset( "SnowQueen_W_forcefield_feedback_effect_red.ServerEventDef" )
A.qAbility = nUtil.SPID( "ability_Muzilius_Q_Pillar" )
A.heldMod = nUtil.SPID( "modifier_Muzilius_Q_Held" )
nAbility.RegisterAbility( "modifier_Muzilius_Q_Aim" )

A[ nAbilityFns.Tick ] = function( p )
  nThread.WaitForever()
end
A[ nAbilityFns.ClientActivate ] = function( p )
  p.forcefields = {}
  p.castPosition = kZeroVector
end
A[ nAbilityFns.ClientTick ] = function( p )
  local a = modifier_Muzilius_Q_Aim
  nThread.WaitForXSeconds( 1, kObjIDNone )
  if p.myObjectID ~= nClient.GetMyPlayerObjectId() then return end
  local function show( effect )
    return nEffect.CreateEffect( true, effect, p.feedbackObject, kZeroVector, kZeroVector, p.myCasterID, p.myCasterTeam, 0,
      kObjIDNone, kZeroVector, 0 )
  end
  p.feedbackObject = nObjectManager.CreateObject( a.object, p.myCasterTeam, kZeroVector, kIdentityQuaternion, 1 )
  p.feedbackEffect, p.red = show( a.effect ), false
  nGameObject.SetIsVisible( p.feedbackObject, false )
  local lastWay = kForwardVector
  while true do
    muzilius_mine = #p.forcefields  -- E and R show a dark icon at 0
    local cursor = nClient.GetMouseoverShootingPosition()
    local near, nearFar = nil, a.snapsWithin
    for _, spot in ipairs( p.forcefields ) do
      local far = nVector.distance( cursor, spot )
      if far < nearFar then near, nearFar = spot, far end
    end
    local held = nModifier.GetFirstModifierByGUID( p.myObjectID, a.heldMod )
    if near ~= nil and held ~= nil and held ~= kObjIDNone and nModifier.GetStackCount( held ) > 0 then
      local way = nVector.direction( cursor, near )
      way.z = 0
      if way.x == 0 and way.y == 0 then way = lastWay end
      lastWay = way
      p.castPosition = near + nVector.normalize( way ) * a.apart
      nGameObject.SetPosition( p.feedbackObject, p.castPosition )
      local bad = not nClient.IsValidTerrainTargetPosition( p.castPosition )
      if bad ~= p.red then
        nEffect.DestroyEffect( p.feedbackObject, true, p.feedbackEffect )
        p.feedbackEffect, p.red = show( bad and a.badSpotEffect or a.effect ), bad
      end
      nGameObject.SetIsVisible( p.feedbackObject, true )
    else
      p.castPosition = kZeroVector
      nGameObject.SetIsVisible( p.feedbackObject, false )
    end
    coroutine.yield()
  end
end
A[ nAbilityFns.ClientEvent ] = function( p )
  -- by place, not by object: pillars never stand within 7 m of each other, and an object that is gone can't be named
  if string.sub( p.eventID, 1, 5 ) == "aura_" then  -- his W: the icon's colour
    if p.myObjectID == nClient.GetMyPlayerObjectId() then muzilius_shown = string.sub( p.eventID, 6 ) end
    return
  end
  local at = p.forcefieldLocation
  for i = #p.forcefields, 1, -1 do
    local dx, dy = p.forcefields[ i ].x - at.x, p.forcefields[ i ].y - at.y
    if dx * dx + dy * dy < 1 then table.remove( p.forcefields, i ) end
  end
  if p.eventID == "forcefield_add" then p.forcefields[ #p.forcefields + 1 ] = nVector.create( at.x, at.y, at.z ) end
end
A[ nAbilityFns.ClientOnAbilityRequest ] = function( p )
  if p.abilityRequestAbilityGUID == modifier_Muzilius_Q_Aim.qAbility and p.castPosition ~= kZeroVector then
    return kObjIDNone, p.castPosition
  end
  return p.abilityRequestTarget, p.abilityRequestTargetPosition
end
A[ nAbilityFns.ClientDeactivate ] = function( p )
  if p.feedbackObject ~= nil then nGameObject.MarkForDelete( p.feedbackObject ) end
end
