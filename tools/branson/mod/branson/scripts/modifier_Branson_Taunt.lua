-- Taunted by Branson: like the game's own fear it holds the target and walks it, but to him, and makes it hit him with its basic attack.
modifier_Branson_Taunt = nAbility.create()
local T = modifier_Branson_Taunt
T.duration = { 1 }
T.activationType = nActivationType.Unique
T.deactivationType = nBit.Or( nDeactivationType.OnDuration, nDeactivationType.OnAgentDeath )
T.descriptors = nDescriptors.IsDebuff
T.requiresAgent = true
T.modifierPriority = nModifierPriorities.Taunted
T.icon = "Heroes/Sculptor/branson/icons/branson_taunt.dds"
T.localizedGroup = nUtil.SPID( "branson" )
T.localizedName = nUtil.ToGUID( "0x4d5b0010" )
T.localizedDescription = nUtil.ToGUID( "0x4d5b0011" )
T.swing = 0.4                 -- seconds the target gets for a swing before it is held again
T.shortest = 3                -- metres: the reach of a basic attack we can't look up
nAbility.RegisterAbility( "modifier_Branson_Taunt" )

-- how far a basic attack reaches: its script's own range
T.reach = {}
T.Reach = function( ability )
  local t, key = modifier_Branson_Taunt, tostring( ability )
  if t.reach[ key ] == nil then
    t.reach[ key ] = t.shortest
    for name, script in pairs( _G ) do
      if type( name ) == "string" and string.sub( name, 1, 8 ) == "ability_" and type( script ) == "table" and tostring( nUtil.SPID( name ) ) == key then
        local r = script.range
        if type( r ) == "table" then r = r[ 1 ] end
        if type( r ) == "number" and r > 0 then t.reach[ key ] = r end
        break
      end
    end
  end
  return t.reach[ key ]
end
-- close enough to hit him: his feet are held, as by a root. Else he walks off as soon as he gets his hands free for the first swing (seen in the match of 2026-12-30: enemies 10 m away in the middle of a taunt)
local function feet( p, held )
  if held and p.root == nil then
    nLocomotion.Stop( p.myObjectID )
    p.root = nAttribute.AddAttributeModifier( p.myObjectID, nAttributeType.Immobilized, 1, nAttributeOp.kAdd )
  elseif not held and p.root ~= nil then
    nAttribute.RemoveAttributeModifier( p.myObjectID, p.root )
    p.root = nil
  end
end
T[ nAbilityFns.Activate ] = function( p )
  local less = nAttribute.GetAttributeValue( p.myObjectID, nAttributeType.CrowdControlDurationDecrease ) or 0
  nModifier.SetDuration( kObjIDNone, ( p.duration or 1 ) * ( 1 - less ) )
  nAttribute.AddAttributeModifier( p.myObjectID, nAttributeType.Silence, 1, nAttributeOp.kAdd )
end
T[ nAbilityFns.Tick ] = function( p )
  local t, me, him = modifier_Branson_Taunt, p.myObjectID, p.myCasterID
  local basic = nAbility.GetAbilityGUIDFromSlot( me, nAbilitySlot.Basic, nAbilityGUIDLookupType.Current )
  local reach = t.Reach( basic )
  while nObjectManager.IsValidObject( him ) and nGameObject.IsAlive( him ) do
    local a, b = nGameObject.GetPosition( me ), nGameObject.GetPosition( him )
    local far = math.sqrt( ( a.x - b.x ) ^ 2 + ( a.y - b.y ) ^ 2 )
    feet( p, far <= reach )
    if far > reach then
      local part = math.max( 1, reach - 0.8 ) / far
      nLocomotion.MoveToPointExact( me, nVector.create( b.x + ( a.x - b.x ) * part, b.y + ( a.y - b.y ) * part, b.z ), false )
    elseif nAbility.GetCooldownRemaining( me, basic ) <= 0 then
      nAbility.ReleaseAgent()                      -- the swing needs its hands free
      nAbility.RequestAbility( basic, me, him, b, 1, 0, nAbilitySlot.Basic, kObjIDNone, true, false, nil )
      nThread.WaitForXSeconds( t.swing, kObjIDNone )
      nThread.WaitForControlOfAgent( me, 1 )
    end
    nThread.WaitForXSeconds( 0.1, kObjIDNone )
  end
end
T[ nAbilityFns.Deactivate ] = function( p )
  feet( p, false )
  if nGameObject.IsAlive( p.myObjectID ) then nLocomotion.Stop( p.myObjectID ) end
end
