-- Branson Q, Chain Slam: throws the offhand shield out in a line; it stays planted on its chain. Pressed again: it comes back and hooks.
-- The shield itself (flight, planted, return, hook) is run by modifier_Branson_Passive. Distances are metres.
ability_Branson_Q_Slam = nAbility.create()
local Q = ability_Branson_Q_Slam

-- ===== values to play with =====
Q.range = { 18 }                      -- the farthest it plants; it goes to the cursor
Q.nearest = 4                         -- and never plants closer than this
Q.width = { 2 }                       -- half the width of the line, out and back
Q.damage = { 60, 95, 130, 165, 200 }  -- once per enemy on the way out, the held shield's type
Q.damageCoefficient = 0.4             -- + this much of his Power
Q.fullCharge = 0.3                    -- + this much at 100 charge (30%)
Q.cooldown = { 14, 13, 12, 11, 10 }   -- starts when the shield is back
Q.windup = 0.2
Q.speed = 55                          -- out
Q.returnSpeed = 45                    -- back: the hooked travel with it
Q.planted = 4                         -- seconds until it comes back by itself
Q.recastAfter = 0.3                   -- the second press counts only this long after it planted
Q.chain = 24                          -- walking farther away than this pulls it back
Q.hookRadius = 4                      -- "next to it": this close to the planted shield, on his side
Q.dropAt = 2.5                        -- the hooked land this far in front of him
-- ===============================

Q.length = Q.range
Q.interfaceType = nAbilityInterfaceType.TerrainPoint
Q.castType = nAbilityCastType.Line
Q.cooldownType = nCooldownType.Manual
Q.revealType = nAbilityRevealType.Always
Q.descriptors = nBit.Or( nDescriptors.IsAoE, nDescriptors.IsPhysicalDamage )
Q.hasteCoefficient = 0.5
Q.shouldPursue = false
Q.castBeyond = true
Q.requiresAgent = false
Q.allowsMovement = true
Q.faceTargetOnCreate = true
Q.icon = "Heroes/Sculptor/branson/icons/branson_q_out.dds"
Q.backIcon = "Heroes/Sculptor/branson/icons/branson_q_back.dds"
Q.localizedGroup = nUtil.SPID( "branson" )
Q.localizedName = nUtil.ToGUID( "0x4d5b0001" )
Q.localizedDescription = nUtil.ToGUID( "0x4d5b0002" )
Q.localizedShortDescription = nUtil.ToGUID( "0x4d5b0003" )
Q.animationState = nUtil.SPID( "sculptor_q_attack" )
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
  local t = nGameSimulator.GetGameTime()
  if s.shield ~= nil then
    if s.shield.phase == "planted" and t - s.shield.at >= q.recastAfter then m.Recall( s, true ) end
    return false
  end
  local from, to = nGameObject.GetPosition( me ), p.targetPosition
  local dx, dy = to.x - from.x, to.y - from.y
  local far = math.sqrt( dx * dx + dy * dy )
  if far < 0.1 then local f = nGameObject.GetFacing( me ) dx, dy, far = f.x, f.y, 1 end
  dx, dy = dx / far, dy / far
  far = math.max( q.nearest, math.min( q.range[ 1 ], far ) )
  if not nAbility.PayCooldownAndMana( false, true ) then return false end
  s.throwing = true
  nGameObject.SetAnimationState( me, q.animationState )
  nThread.WaitForXSeconds( q.windup, p.snapshot )
  s.throwing = nil
  if not nGameObject.IsAlive( me ) or m.Stunned( me ) or s.bulwark ~= nil or s.spin ~= nil then  -- stopped before it left his arm
    nAbility.SetCooldownRemaining( me, 1, q.me )
    return false
  end
  m.Throw( s, nVector.create( dx, dy, 0 ), far, p.rank )
end
Q[ nAbilityFns.Deactivate ] = function( p )
  local s = branson and branson[ tostring( p.myObjectID ) ]
  if s ~= nil then s.throwing = nil end
end
