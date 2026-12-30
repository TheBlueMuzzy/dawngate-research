-- On his own screen: what the icons show. branson_held 1 / 2, branson_planted, branson_ready (enough charge for R).
modifier_Branson_Screen = nAbility.create()
local A = modifier_Branson_Screen
A.deactivationType = nDeactivationType.OnAgentDestroyed
A.activationType = nActivationType.Unique
nAbility.RegisterAbility( "modifier_Branson_Screen" )

A[ nAbilityFns.Tick ] = function( p ) nThread.WaitForever() end
A[ nAbilityFns.ClientActivate ] = function( p ) branson_file_token, branson_landing, branson_reach, branson_reachAs, branson_reachAt = nil, nil, nil, "-", 0 end
-- The launcher on his PC has to know that he plays Branson: then it presses W and R once more when they come up (heldkeys.go).
-- An unknown ability name is harmless and lands in the game's own log, which the launcher reads.
A[ nAbilityFns.ClientTick ] = function( p )
  nThread.WaitForXSeconds( 1, kObjIDNone )
  if p.myObjectID ~= nClient.GetMyPlayerObjectId() then return end
  branson_held, branson_planted, branson_ready = 1, false, false
  for i = 1, 32 do                                         -- does the match read keys.lua? Then its messages carry the file's token
    if branson_file_token ~= nil then break end
    nThread.WaitForXSeconds( 0.25, kObjIDNone )
  end
  -- one line only: the game leaves out lines that come often
  nAbility.RegisterAbility( branson_file_token == nil and "branson_keys_on" or "branson_keys_file_" .. branson_file_token )
  -- Q held: the circle where it would land goes with the cursor, no farther than the reach has grown [M]. An unseen thing on his own screen carries it, as Sakari's does
  local q, aim, look = ability_Branson_Q_Slam, nil, nil
  while true do
    if branson_reachAs ~= "-" and branson_reachAs ~= nil then
      local me, to = nGameObject.GetPosition( p.myObjectID ), nClient.GetMouseoverShootingPosition()
      local far = q.reach + ( q.range[ 1 ] - q.reach ) * math.min( 1, ( nGameSimulator.GetGameTime() - branson_reachAt ) / q.grow )
      if branson_reachAs == "f" then far = q.range[ 1 ] end
      local dx, dy = to.x - me.x, to.y - me.y
      local long = math.sqrt( dx * dx + dy * dy )
      local face = nGameObject.GetFacing( p.myObjectID )
      if long < 0.1 then dx, dy, long = face.x, face.y, 1 end
      local want = math.max( q.nearest, math.min( far, long ) )
      local at = nVector.create( me.x + dx / long * want, me.y + dy / long * want, want == long and to.z or me.z )
      if aim == nil then aim = nObjectManager.CreateObject( nUtil.GetAsset( "LuaJobObjectWithGraphicsClientOnly.Noun" ), p.myTeam, at, kIdentityQuaternion, 1 ) end
      nGameObject.SetPosition( aim, at )
      if look == nil then look = nEffect.CreateEffect( true, nUtil.GetAsset( "branson_aim.ServerEventDef" ), aim, kZeroVector, kZeroVector, p.myObjectID, p.myTeam, 0, kObjIDNone, kZeroVector, 0 ) end
    elseif look ~= nil then
      nEffect.DestroyEffect( aim, true, look )
      look = nil
    end
    coroutine.yield()
  end
end
A[ nAbilityFns.ClientEvent ] = function( p )
  if p.myObjectID ~= nClient.GetMyPlayerObjectId() then return end
  if string.sub( p.eventID, 1, 2 ) ~= "b_" then return end
  branson_held = tonumber( string.sub( p.eventID, 3, 3 ) ) or 1
  branson_planted = string.sub( p.eventID, 4, 4 ) == "p"
  branson_ready = string.sub( p.eventID, 5, 5 ) == "r"
  -- a blue circle around the planted shield: that is where E lands and smashes. castType Self should take the one around him away, but on hover it still shows (seen 2026-12-29)
  ability_Branson_E_Pull.castType = branson_planted and nAbilityCastType.Self or nAbilityCastType.Burst
  if branson_planted and branson_landing == nil then
    branson_landing = nEffect.CreateEffect( true, nUtil.GetAsset( "branson_landing.ServerEventDef" ), kObjIDNone, p.forcefieldLocation, kZeroVector, p.myObjectID, p.myTeam, 0, kObjIDNone, kZeroVector, 0 )
  elseif not branson_planted and branson_landing ~= nil then
    nEffect.DestroyEffect( kObjIDNone, false, branson_landing )
    branson_landing = nil
  end
  local reach = string.sub( p.eventID, 6, 6 )                -- Q held: the circle he can throw into, growing, then full
  if reach ~= branson_reachAs then
    if branson_reach ~= nil then nEffect.DestroyEffect( p.myObjectID, false, branson_reach ) branson_reach = nil end
    if reach == "g" then branson_reachAt = nGameSimulator.GetGameTime() end
    branson_reachAs = reach
    if reach ~= "-" then
      branson_reach = nEffect.CreateEffect( true, nUtil.GetAsset( reach == "g" and "branson_reach_grow.ServerEventDef" or "branson_reach.ServerEventDef" ), p.myObjectID, kZeroVector, kZeroVector, p.myObjectID, p.myTeam, 0, kObjIDNone, kZeroVector, 0 )
    end
  end
  if string.sub( p.eventID, 7, 7 ) == "k" then branson_file_token = string.sub( p.eventID, 8 ) end
end
-- every press of Q takes the cursor along: the one when the key comes up says where to throw (Beryl's Q does it so)
A[ nAbilityFns.ClientOnAbilityRequest ] = function( p )
  if p.abilityRequestAbilityGUID == ability_Branson_Q_Slam.me and p.myObjectID == nClient.GetMyPlayerObjectId() then
    return kObjIDNone, nClient.GetMouseoverShootingPosition()
  end
  return p.abilityRequestTarget, p.abilityRequestTargetPosition
end
