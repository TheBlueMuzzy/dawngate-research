-- Branson Q, Chain Slam: slams the offhand shield into the ground where he points: damage in a circle there. It stays planted on its chain.
-- Pressed again: it comes back and hooks.
-- The shield itself (flight, planted, return, hook) is run by modifier_Branson_Passive. Distances are metres.
ability_Branson_Q_Slam = nAbility.create()
local Q = ability_Branson_Q_Slam

-- ===== values to play with =====
Q.range = { 26.5 }                    -- the farthest it lands, as far as Kahgen's hook; it goes to the cursor
Q.nearest = 2.5                       -- and never lands closer than this
Q.radius = { 5 }                      -- the slam: everyone this close to where it lands is hit
Q.damage = { 70, 115, 165, 210, 255 } -- the slam, the held shield's type
Q.damageCoefficient = 0.7             -- + this much of his Power
Q.fullCharge = 0.4                    -- + this much at 100 charge (40%)
Q.cooldown = { 10, 9, 8, 7, 6 }       -- starts when the shield leaves his arm; anew when he walks too far from it (Q.chain)
Q.windup = 0.85                       -- he stops: the shield drops behind him and lies there, he leans in, then swings it over his head ... (make.js HEAVE is the same) [M]
Q.drop = 0.15                         -- the shield hits the ground behind him (make.js DROP is the same) ...
Q.dropBack, Q.dropSide = 4.4, 0     -- ... this far behind him and to its side
Q.leaveBack, Q.leaveUp = 3.1, 9.8     -- where it is when it leaves him: still behind him and above
Q.flight = 0.3                        -- ... and comes down in a bow: seconds to where it lands, near or far
Q.bow = 1                             -- how much higher that bow goes
Q.warn = false                        -- true: everyone sees a ring where it will land [M: "Maybe not right now. let's test it"]
Q.stunned = 1                         -- stunned in the wind-up: seconds until he can try again
Q.returnSpeed = 60                    -- back; the hooked travel with it [M: the same 80% of 75]
Q.planted = 10                        -- seconds until it comes back by itself
Q.recastAfter = 0.3                   -- pressed again sooner after it planted: it comes back at this moment
Q.chain = 36                          -- farther away from the planted shield than this: it comes back by itself and the cooldown starts anew [M]. E reaches it from anywhere within
-- the hook: a box, one shaper big, that starts at the shield and points at him. It rides home with the shield. Bodies count: touching it is enough
Q.hookLong = 3                        -- from the shield towards him
Q.hookBack = 0.5                      -- and this much behind it
Q.hookWide = 1.5                      -- to each side
Q.ahead = 0.8                         -- they hang this far in front of the shield
Q.scoop = 0                           -- seconds to get there. Not 0 = they trail behind the shield
Q.dropAt = 2.5                        -- the hooked land this far in front of him
-- ===============================

Q.interfaceType = nAbilityInterfaceType.TerrainPoint
Q.castType = nAbilityCastType.Circle
Q.cooldownType = nCooldownType.Manual
Q.revealType = nAbilityRevealType.Always
Q.descriptors = nBit.Or( nDescriptors.IsAoE, nDescriptors.IsPhysicalDamage )
Q.hasteCoefficient = 0.5
Q.shouldPursue = false
Q.castBeyond = true
Q.requiresAgent = true
Q.allowsMovement = false
Q.faceTargetOnCreate = true
Q.icon = "Heroes/Sculptor/branson/icons/branson_q.dds"
Q.backIcon = "Heroes/Sculptor/branson/icons/branson_q_back.dds"
Q.localizedGroup = nUtil.SPID( "branson" )
Q.localizedName = nUtil.ToGUID( "0x4d5b0001" )
Q.localizedDescription = nUtil.ToGUID( "0x4d5b0002" )
Q.localizedShortDescription = nUtil.ToGUID( "0x4d5b0003" )
Q.me = nUtil.SPID( "ability_Branson_Q_Slam" )
nAbility.RegisterAbility( "ability_Branson_Q_Slam" )

Q[ nAbilityFns.TranslateToken ] = function( p )
  local q = ability_Branson_Q_Slam
  p.translatedToken = 0
  if p.token == "damage" then p.translatedToken = nAbility.GetRankedValue( q.damage, p.rank )
  elseif p.token == "addDamage" then p.translatedToken = nAttribute.GetAttributeValue( p.myObjectID, nAttributeType.Power ) * q.damageCoefficient
  elseif p.token == "planted" then p.translatedToken = q.planted
  elseif p.token == "charge" then p.translatedToken = q.fullCharge * 100 end
  return p.translatedToken
end
Q[ nAbilityFns.GetIcon ] = function( p )
  local q = ability_Branson_Q_Slam
  return branson_planted and q.backIcon or q.icon
end
Q[ nAbilityFns.CanUse ] = function( p )
  local s = branson and branson[ tostring( p.myObjectID ) ]
  if s == nil then return true end                      -- the player's own game: the match decides
  if s.bulwark ~= nil or s.spin ~= nil then return false end
  return s.shield == nil or s.shield.phase == "planted"
end
Q[ nAbilityFns.Tick ] = function( p )
  local q, m, me = ability_Branson_Q_Slam, modifier_Branson_Passive, p.myObjectID
  local s = m.State( me )
  if s.bulwark ~= nil or s.spin ~= nil or s.throwing then return false end
  if s.shield ~= nil then
    m.PullBack( s )
    return false
  end
  local from, to = nGameObject.GetPosition( me ), p.targetPosition
  local dx, dy = to.x - from.x, to.y - from.y
  local far = math.sqrt( dx * dx + dy * dy )
  if far < 0.1 then local f = nGameObject.GetFacing( me ) dx, dy, far = f.x, f.y, 1 end
  dx, dy = dx / far, dy / far
  far = math.max( q.nearest, math.min( q.range[ 1 ], far ) )
  s.throwing = true
  nLocomotion.Stop( me )
  nGameObject.SetAnimationState( me, m.heaves[ s.held ] )
  if q.warn then
    local lands = math.max( 1, m.Free( me, nVector.create( dx, dy, 0 ), far ) )
    nEffect.CreateEffect( false, nUtil.GetAsset( "branson_q_warning.ServerEventDef" ), kObjIDNone, nVector.create( from.x + dx * lands, from.y + dy * lands, from.z ), kZeroVector, me, s.team, 0, kObjIDNone, kZeroVector, 0 )
  end
  nThread.WaitForXSeconds( q.drop, p.snapshot )
  if nGameObject.IsAlive( me ) and not m.Stunned( me ) then
    local side = s.held == 2 and 1 or -1                 -- Sanctum held: the right arm drops Sentinel's
    nEffect.CreateEffect( false, nUtil.GetAsset( "branson_drop.ServerEventDef" ), kObjIDNone,
      nVector.create( from.x - dx * q.dropBack + dy * side * q.dropSide, from.y - dy * q.dropBack - dx * side * q.dropSide, from.z ), kZeroVector, me, s.team, 0, kObjIDNone, kZeroVector, 0 )
  end
  nThread.WaitForXSeconds( q.windup - q.drop, p.snapshot )
  s.throwing = nil
  if not nGameObject.IsAlive( me ) or m.Stunned( me ) or s.bulwark ~= nil or s.spin ~= nil then  -- stopped before it left his arm
    nAbility.SetCooldownRemaining( me, q.stunned, q.me )
    return false
  end
  m.Throw( s, nVector.create( dx, dy, 0 ), far, p.rank )
end
Q[ nAbilityFns.Deactivate ] = function( p )
  local s = branson and branson[ tostring( p.myObjectID ) ]
  if s ~= nil and s.throwing then                       -- a stun broke it off
    s.throwing = nil
    nAbility.SetCooldownRemaining( p.myObjectID, ability_Branson_Q_Slam.stunned, ability_Branson_Q_Slam.me )
  end
end
