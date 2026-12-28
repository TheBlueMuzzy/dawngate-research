-- On his own screen: what the icons show. branson_held 1 / 2, branson_planted, branson_ready (enough charge for R).
modifier_Branson_Screen = nAbility.create()
local A = modifier_Branson_Screen
A.deactivationType = nDeactivationType.OnAgentDestroyed
A.activationType = nActivationType.Unique
nAbility.RegisterAbility( "modifier_Branson_Screen" )

A[ nAbilityFns.Tick ] = function( p ) nThread.WaitForever() end
A[ nAbilityFns.ClientActivate ] = function( p ) p.told = false end
-- The launcher on his PC has to know that he plays Branson: then it presses W and R once more when they come up (heldkeys.go).
-- An unknown ability name is harmless and lands in the game's own log, which the launcher reads.
A[ nAbilityFns.ClientTick ] = function( p )
  nThread.WaitForXSeconds( 1, kObjIDNone )
  if p.myObjectID ~= nClient.GetMyPlayerObjectId() then return end
  branson_held, branson_planted, branson_ready = 1, false, false
  nAbility.RegisterAbility( "branson_keys_on" )
  nThread.WaitForever()
end
A[ nAbilityFns.ClientEvent ] = function( p )
  if p.myObjectID ~= nClient.GetMyPlayerObjectId() then return end
  if string.sub( p.eventID, 1, 2 ) ~= "b_" then return end
  branson_held = tonumber( string.sub( p.eventID, 3, 3 ) ) or 1
  branson_planted = string.sub( p.eventID, 4, 4 ) == "p"
  branson_ready = string.sub( p.eventID, 5, 5 ) == "r"
end
