-- Branson Q, Chain Slam [M]. Hold: the offhand shield circles around him on its chain and hits who is near, and the reach of the throw grows (a circle on his own
-- screen). Let go: it flies to the cursor, or as far towards it as the circle goes, and slams. It is stuck there for a moment; pressed again it comes back and hooks.
-- One press starts it. The launcher presses once more when the key comes up (heldkeys.go), and that press brings the cursor along.
-- The shield itself (spin, flight, planted, return, hook) is run by modifier_Branson_Passive. Distances are metres.
ability_Branson_Q_Slam = nAbility.create()
local Q = ability_Branson_Q_Slam

-- ===== values to play with =====
Q.range = { 26.5 }                    -- the farthest it lands, as far as Kahgen's hook; it goes to the cursor
Q.nearest = 2.5                       -- and never lands closer than this
Q.reach = 0                           -- the circle starts at nothing (but it never lands closer than Q.nearest) ...
Q.grow = 1.5                          -- ... and takes this many seconds to the whole range [M] (make.js GROW is the same)
Q.hold = 3                            -- longest hold, as long as Petrus's spin; then it is thrown at the cursor (heldkeys.go, heldKeysMost)
Q.spinRadius = 6                      -- the circling shield hits who is this close (make.js TWIRL is the same)
Q.every = 0.5                         -- as Petrus's spin: a hit every half second [M]; the first after half a second, so a tap spends nothing
Q.radius = { 5 }                      -- the slam: everyone this close to where it lands is hit
-- one amount of damage for the whole ability [M], like R's charge: the spin spends it hit by hit (enemy near or not), the slam deals what is left
Q.damage = { 55, 90, 120, 155, 185 }  -- all of it: a tap's slam, or spin + slam together. With Power and charge: an average area ability at 50 charge, less at 0, more at 100 [M]
Q.damageCoefficient = 0.45            -- + this much of his Power
Q.spinShare = 0.8                     -- the spin can spend this much of it, at the longest hold; so the slam always keeps the rest (20%) [M]
Q.fullCharge = 0.45                   -- + this much at 100 charge (45%)
Q.cooldown = { 14, 13, 12, 11, 10 }   -- as Kahgen's hook [M: longer]. Starts when the shield is back on his arm [M] (wipeShield)
Q.leaveBack, Q.leaveUp = 4, 7.5       -- where it is when it leaves him: behind him and above, out of its circle
Q.flight = 0.3                        -- ... and comes down in a bow: seconds to where it lands, near or far
Q.bow = 1                             -- how much higher that bow goes
Q.stunned = 1                         -- stunned while it circles: it drops, and seconds until he can try again
Q.returnSpeed = 90                    -- back, fast [M]; the hooked travel with it
Q.toHand = 3.6            -- so much higher it comes in than it stood: at the hand that takes it
Q.planted = 10                        -- seconds until it comes back by itself
Q.stuck = 0.5                         -- stuck in the ground: seconds after it landed until he can pull it back [M]
Q.chain = 36                          -- farther away from the planted shield than this: it comes back by itself [M]. E reaches it from anywhere within
-- the hook [M]: a box on his side of the shield only, 6 m wide across the chain, 2 m deep. It rides home with the shield and takes every enemy
-- shaper whose body it touches; no minions or monsters
Q.hookLong = 2                        -- from the shield towards him
Q.hookWide = 3                        -- to each side of the chain
Q.body = 0.75                         -- half a shaper: touching is enough
-- the thrown shield grows as it hits the ground and stays big until it is home [M]: as wide as the hook's box
Q.big = 2                             -- times as large: about 5.5 m wide
Q.bigLift = 0.7                       -- its middle is this far above the ground then: about half of it is buried [M]
Q.growing = 0.1                       -- seconds, the last of its flight
Q.shrinking = 0.15                    -- seconds, when it is back with him
Q.ahead = 0.8                         -- they hang this far in front of the shield
Q.scoop = 0                           -- seconds to get there. Not 0 = they trail behind the shield
Q.dropAt = 2.5                        -- the hooked land this far in front of him
-- ===============================

-- a cast on himself is never refused ("Invalid target area", "Out of range"), whatever the cursor is on; modifier_Branson_Screen puts the cursor into it
Q.interfaceType = nAbilityInterfaceType.SelfCast
Q.castType = nAbilityCastType.Self
Q.castOnTopFlags = nCastOnTopFlags.CastOnTop
Q.cooldownType = nCooldownType.Manual
Q.revealType = nAbilityRevealType.Always
Q.descriptors = nBit.Or( nDescriptors.IsAoE, nDescriptors.IsPhysicalDamage, nDescriptors.IgnoreSilence )   -- letting go while silenced must be heard; M.KeyQ starts nothing then
Q.hasteCoefficient = 0.5
Q.shouldPursue = false
Q.castBeyond = true
Q.requiresAgent = false
Q.allowsMovement = true
Q.faceTargetOnCreate = false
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
  elseif p.token == "spinShare" then p.translatedToken = q.spinShare * 100
  elseif p.token == "slamShare" then p.translatedToken = ( 1 - q.spinShare ) * 100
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
  return s.bulwark == nil and s.spin == nil and s.shield == nil
end
Q[ nAbilityFns.Tick ] = function( p )
  local m = modifier_Branson_Passive
  m.KeyQ( m.State( p.myObjectID ), p.rank, p.targetPosition )
end
