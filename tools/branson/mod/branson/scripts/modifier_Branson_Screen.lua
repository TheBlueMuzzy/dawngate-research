-- On his own screen: what the icons show. branson_held 1 / 2, branson_planted, branson_ready (enough charge for R).
modifier_Branson_Screen = nAbility.create()
local A = modifier_Branson_Screen
A.deactivationType = nDeactivationType.OnAgentDestroyed
A.activationType = nActivationType.Unique
nAbility.RegisterAbility( "modifier_Branson_Screen" )

A[ nAbilityFns.Tick ] = function( p ) nThread.WaitForever() end
A[ nAbilityFns.ClientActivate ] = function( p ) branson_file_token, branson_landing, branson_reach, branson_reachAs = nil, nil, nil, "-" end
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
  nThread.WaitForever()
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
