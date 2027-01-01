-- Branson E, Chain Shield. A shield is planted: he pulls himself to it and smashes where he lands, the shield stays.
-- No shield is out: he smashes where he stands [M]. While one is out he never does that [M]:
--   still in Q's wind-up: the game itself keeps the press until Q lets go of him (its one-place queue; needs requiresAgent on both)
--   still flying out: he waits for it to land. Flying home: he smashes when he has it. A wall between: he dashes up to the wall
ability_Branson_E_Pull = nAbility.create()
local E = ability_Branson_E_Pull

-- ===== values to play with =====
E.damage = { 50, 85, 115, 145, 175 }   -- the type of the shield he isn't holding [M]
E.damageCoefficient = 0.45            -- + this much of his Power
E.fullCharge = 0.6                    -- + this much at 100 charge: E gains the most from it [M]. With Q: an average area ability at 50 charge, less at 0, more at 100 [M] (tools/branson/sim/charge50.py)
E.slow = { 0.10, 0.125, 0.15, 0.175, 0.20 }  -- everyone hit walks this much slower at 0 charge ...
E.slowCharged = { 0.10, 0.125, 0.15, 0.175, 0.20 }  -- ... + this much at 100: twice as strong. Rank 5 at 50 charge = 30% [M 2027-01-01: tied to charge, by rank]
E.slowLong = 1.5                        -- seconds, whatever his charge
E.radius = { 9.5 }                      -- a half circle towards the cursor, the middle of its flat side on him [M 2027-01-01]. It reaches as far as the old circle did (5.5 m around a point 4 m ahead)
E.cooldown = { 7, 6.25, 5.5, 4.75, 4 }
E.speed = 65
E.stopsShort = 2                      -- he lands this far behind the big shield, on the side he came from [M]; the smash is around the shield
E.waitsHome = 0.6                     -- the shield is flying home: he waits for it if it is there this soon, else E does nothing (and has no cooldown)
E.windup = 0.25                       -- without a planted shield: from the key to the smash
-- ===============================

E.faceTargetOnCreate = false             -- else the game turns him away as he casts: "in front" was behind him
E.interfaceType = nAbilityInterfaceType.SelfCast
E.castType = nAbilityCastType.Self          -- no blue circle around him: the smash is a half circle towards the cursor
E.cooldownType = nCooldownType.Manual
E.revealType = nAbilityRevealType.Always
E.descriptors = nBit.Or( nDescriptors.IsAoE, nDescriptors.IsPhysicalDamage, nDescriptors.IsHighMobility )
E.hasteCoefficient = 0.5
E.shouldPursue = false
E.requiresAgent = true
E.useModifierPriority = true
E.modifierPriority = nModifierPriorities.Charge
E.icon = "Heroes/Sculptor/branson/icons/branson_e.dds"
E.darkIcon = "Heroes/Sculptor/branson/icons/branson_e_dark.dds"
E.localizedGroup = nUtil.SPID( "branson" )
E.localizedName = nUtil.ToGUID( "0x4d5b0004" )
E.localizedDescription = nUtil.ToGUID( "0x4d5b0005" )
E.localizedShortDescription = nUtil.ToGUID( "0x4d5b0006" )
E.animationState = nUtil.SPID( "sculptor_e_attack" )
E.me = nUtil.SPID( "ability_Branson_E_Pull" )
-- Salous's dash (glow and ring). His whole one, without "sans_speed", paints the screen white on Branson
E.dashEffect = nUtil.GetAsset( "salous_default_echo_dash_effect_sans_speed.ServerEventDef" )
nAbility.RegisterAbility( "ability_Branson_E_Pull" )
E.Undash = function( p )
  if p.dash ~= nil then nEffect.DestroyEffect( p.myObjectID, false, p.dash ) p.dash = nil end
end

E[ nAbilityFns.TranslateToken ] = function( p )
  local e = ability_Branson_E_Pull
  p.translatedToken = 0
  if p.token == "damage" then p.translatedToken = nAbility.GetRankedValue( e.damage, p.rank )
  elseif p.token == "addDamage" then p.translatedToken = nAttribute.GetAttributeValue( p.myObjectID, nAttributeType.Power ) * e.damageCoefficient
  elseif p.token == "charge" then p.translatedToken = e.fullCharge * 100
  elseif p.token == "slow" then p.translatedToken = nAbility.GetRankedValue( e.slow, p.rank ) * 100
  elseif p.token == "slowFull" then p.translatedToken = ( nAbility.GetRankedValue( e.slow, p.rank ) + nAbility.GetRankedValue( e.slowCharged, p.rank ) ) * 100
  elseif p.token == "slowLong" then p.translatedToken = e.slowLong end
  return p.translatedToken
end
E[ nAbilityFns.GetIcon ] = function( p )
  local e = ability_Branson_E_Pull
  return e.icon
end
E[ nAbilityFns.CanUse ] = function( p )
  local s = branson and branson[ tostring( p.myObjectID ) ]
  if s == nil then return true end
  return s.bulwark == nil and s.spin == nil and not s.throwing
end
E[ nAbilityFns.Tick ] = function( p )
  local e, m, me = ability_Branson_E_Pull, modifier_Branson_Passive, p.myObjectID
  local s = m.State( me )
  if s.bulwark ~= nil or s.spin ~= nil or s.throwing or m.JustLearned( s, e.me ) then return false end
  local aim = p.targetPosition                                                                              -- where the cursor was when he pressed
  local planted = s.shield ~= nil and ( s.shield.phase == "planted" or s.shield.phase == "out" )   -- from anywhere, wherever the cursor is [M]
  if planted and m.Rooted( me ) then return false end
  if s.shield ~= nil and not planted and s.shield.start + s.shield.long - nGameSimulator.GetGameTime() > e.waitsHome then return false end   -- too long to stand still for
  if not nAbility.PayCooldownAndMana( true, true ) then return false end
  if not planted then
    local waited = s.shield ~= nil
    while s.shield ~= nil do nThread.WaitForXSeconds( 0.03, p.snapshot ) end                             -- on its way home
    if not nGameObject.IsAlive( me ) or m.Stunned( me ) then return end
    m.TurnTo( s, aim )
    nGameObject.SetAnimationState( me, m.SlamMove( me ) )
    if waited then nGameObject.SetOverlayAnimationState( me, m.SlamMove( me ) ) end                      -- instead of the arm that has just caught it
    nThread.WaitForXSeconds( e.windup, p.snapshot )
    if nGameObject.IsAlive( me ) and not m.Stunned( me ) and s.bulwark == nil and s.spin == nil then
      m.Smash( s, p.rank, aim )
    end
    return
  end
  local from, to = nGameObject.GetPosition( me ), s.shield.pos
  local dx, dy = to.x - from.x, to.y - from.y
  local far = math.sqrt( dx * dx + dy * dy )
  s.pulling = true
  while s.shield ~= nil and s.shield.phase == "out" do nThread.WaitForXSeconds( 0.03, p.snapshot ) end   -- pressed while it still flies: he goes when it lands
  if not nGameObject.IsAlive( me ) or m.Stunned( me ) then s.pulling = nil return end
  from = nGameObject.GetPosition( me )
  dx, dy = to.x - from.x, to.y - from.y
  far = math.sqrt( dx * dx + dy * dy )
  nGameObject.SetAnimationState( me, e.animationState )
  local go = far > e.stopsShort + 0.1 and m.Free( me, nVector.create( dx / far, dy / far, 0 ), far - e.stopsShort ) or 0                                                 -- as far as his hook drags anyone: up to the wall
  if go > 0.3 then
    nGameObject.SetOverlayAnimationState( me, m.reaches[ s.held ][ 1 ] )                                  -- his hand on the chain. Straight ahead: the pull turns him to the shield
    local part = go / far
    local spot = nVector.create( from.x + dx * part, from.y + dy * part, to.z )
    p.dash = nEffect.CreateEffect( true, e.dashEffect, me, kZeroVector, kZeroVector, me, p.myTeam, 0, kObjIDNone, kZeroVector, 0 )
    p.charge = nCharge.ChargeToPosition( e, me, kZeroVector, spot, e.speed, true )
    nCharge.WaitForChargeComplete( me )
    e.Undash( p )
    if nGameObject.IsAlive( me ) then nGameObject.SetOverlayAnimationState( me, m.tucks[ s.held ] ) end  -- and lets go of it
  end
  s.pulling = nil
  if not nGameObject.IsAlive( me ) then return end
  -- the cursor was near where he lands: at it. Else the way it pointed from where he started (on himself: the way he flew), or a cursor left behind would turn the smash around
  local at = nGameObject.GetPosition( me )
  if aim == nil or ( aim.x - at.x ) ^ 2 + ( aim.y - at.y ) ^ 2 > e.radius[ 1 ] ^ 2 then
    local x, y = aim ~= nil and aim.x - from.x or 0, aim ~= nil and aim.y - from.y or 0
    if x * x + y * y < 1 then x, y = dx, dy end
    aim = nVector.create( at.x + x, at.y + y, at.z )
  end
  m.TurnTo( s, aim )
  m.Smash( s, p.rank, aim )                                                                                 -- from where he landed (or a wall stopped him) towards the cursor
end
E[ nAbilityFns.Deactivate ] = function( p )
  local s = branson and branson[ tostring( p.myObjectID ) ]
  if s ~= nil then s.pulling = nil end
  ability_Branson_E_Pull.Undash( p )
  if p.charge ~= nil then nCharge.ChargeCleanup( p.myObjectID, p.charge ) end
end
