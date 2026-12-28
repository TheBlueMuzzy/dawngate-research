-- On his own screen: what the icons show. branson_held 1 / 2, branson_planted, branson_ready (enough charge for R).
modifier_Branson_Screen = nAbility.create()
local A = modifier_Branson_Screen
A.deactivationType = nDeactivationType.OnAgentDestroyed
A.activationType = nActivationType.Unique
nAbility.RegisterAbility( "modifier_Branson_Screen" )
A[ nAbilityFns.Tick ] = function( p ) nThread.WaitForever() end
A[ nAbilityFns.ClientEvent ] = function( p )
  if p.myObjectID ~= nClient.GetMyPlayerObjectId() or string.sub( p.eventID, 1, 2 ) ~= "b_" then return end
  branson_held = tonumber( string.sub( p.eventID, 3, 3 ) ) or 1
  branson_planted = string.sub( p.eventID, 4, 4 ) == "p"
  branson_ready = string.sub( p.eventID, 5, 5 ) == "r"
end
