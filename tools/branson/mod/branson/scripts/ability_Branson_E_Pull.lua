-- Branson E, Chain Shield. A shield is planted: he pulls himself to it and smashes where he lands, the shield stays.
-- None is planted: he smashes where he stands [M].
ability_Branson_E_Pull = nAbility.create()
local E = ability_Branson_E_Pull

-- ===== values to play with =====
E.damage = { 50, 85, 120, 155, 190 }  -- the held shield's type
E.damageCoefficient = 0.4             -- + this much of his Power
E.fullCharge = 0.15                   -- + this much at 100 charge (15%)
E.radius = { 5.5 }                    -- the smash ...
E.ahead = 2                           -- ... around a point this far in front of him, where his shield comes down [M]
E.cooldown = { 14, 13, 12, 11, 10 }
E.speed = 65
E.stopsShort = 1.5                    -- he lands this far before the shield
E.windup = 0.25                       -- without a planted shield: from the key to the smash
-- ===============================

E.interfaceType = nAbilityInterfaceType.SelfCast
E.castType = nAbilityCastType.Self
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
  elseif p.token == "charge" then p.translatedToken = e.fullCharge * 100 end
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
  if s.bulwark ~= nil or s.spin ~= nil or s.throwing then return false end
  local planted = s.shield ~= nil and ( s.shield.phase == "planted" or s.shield.phase == "out" )   -- from anywhere, wherever the cursor is [M]
  if planted and #m.Walls( me, nGameObject.GetPosition( me ), s.shield.pos ) > 0 then planted = false end   -- a wall between: he smashes where he stands
  if planted and m.Rooted( me ) then return false end
  if not nAbility.PayCooldownAndMana( true, true ) then return false end
  if not planted then
    nGameObject.SetAnimationState( me, m.SlamMove( me ) )
    nThread.WaitForXSeconds( e.windup, p.snapshot )
    if nGameObject.IsAlive( me ) and not m.Stunned( me ) and s.bulwark == nil and s.spin == nil then
      m.Smash( s, p.rank )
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
  if far > e.stopsShort + 0.3 then
    local part = ( far - e.stopsShort ) / far
    local spot = nVector.create( from.x + dx * part, from.y + dy * part, to.z )
    local found, free = nLocomotion.GetClosestPosition( me, spot )
    p.dash = nEffect.CreateEffect( true, e.dashEffect, me, kZeroVector, kZeroVector, me, p.myTeam, 0, kObjIDNone, kZeroVector, 0 )
    p.charge = nCharge.ChargeToPosition( e, me, kZeroVector, found and free or spot, e.speed, true )
    nCharge.WaitForChargeComplete( me )
    e.Undash( p )
  end
  s.pulling = nil
  if not nGameObject.IsAlive( me ) then return end
  m.Smash( s, p.rank )
end
E[ nAbilityFns.Deactivate ] = function( p )
  local s = branson and branson[ tostring( p.myObjectID ) ]
  if s ~= nil then s.pulling = nil end
  ability_Branson_E_Pull.Undash( p )
  if p.charge ~= nil then nCharge.ChargeCleanup( p.myObjectID, p.charge ) end
end
