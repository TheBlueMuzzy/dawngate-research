-- Beryl W: which aura the next pillars get. Each press goes on: Speed (blue), Heal (green), Attack speed (purple).
-- A pillar keeps the aura it was dropped with. Before W is learned: Speed, with the numbers of rank 1.
-- Once learned: standing in one of her own pillars' auras puts that aura around her too, and she carries it for a while
-- after she left (DECIDED 2026-12-31). One of each kind; a second pillar of a kind only starts its time again.
ability_Beryl_W_Aura = nAbility.create()
local W = ability_Beryl_W_Aura

-- ===== values to play with: per pillar, per rank. The same auras add up =====
W.allySpeed = { 0.07, 0.09, 0.11, 0.13, 0.15 }
W.enemySlow = { 0.12, 0.14, 0.16, 0.18, 0.20 }
W.allyAttack = { 0.08, 0.11, 0.14, 0.17, 0.20 }
W.enemyAttack = { 0.07, 0.09, 0.11, 0.13, 0.15 }
W.heal = { 8, 9, 10, 11, 12 }        -- Health per second, as health regen (a healing potion is 10). Strong early, then nearly flat:
                                     -- late, the many pillars of R make it big, not the rank (DECIDED 2026-12-31)
W.healCoefficient = 0.03             -- + this much of her Power
W.ownRadius = 10                     -- how far every aura she carries reaches: the same as a pillar (DECIDED 2026-12-31). Its rings show this
                                     -- reach: thin lines at 10, 9.5 and 9 m (art/effects.js, beryl_carry), the aura she has had longest outside.
                                     -- One falls off = the others move out. Another reach needs other rings: change both
W.carried = 3                        -- seconds it stays around her after she left the pillar's ring, the same at every rank
W.shred = { 0.015, 0.0175, 0.02, 0.0225, 0.025 }  -- Armor and Magic Resistance lost per second
W.shredMost = { 0.08, 0.11, 0.14, 0.17, 0.20 }    -- never more than this, however many pillars
W.shredStays = 4                     -- seconds after the last pulse
W.slowLimit = 0.60                   -- slows and slower attacks: all pillars together
-- ===============================
W.order = { "speed", "heal", "attack" }

W.cooldown = { 0 }
W.interfaceType = nAbilityInterfaceType.SelfCast
W.castType = nAbilityCastType.Self
W.castOnTopFlags = nCastOnTopFlags.CastOnTop
W.cooldownType = nCooldownType.Manual
W.descriptors = nDescriptors.DoesNotGenerateAbilityUsedCallback  -- a switch sets off no items
W.hasteCoefficient = 0
W.requiresAgent = false
W.allowsMovement = true
W.faceTargetOnCreate = false
W.icon = "Heroes/Sculptor/beryl/icons/beryl_w_speed.dds"  -- mod.json, icons
W.icons = {
  speed = "Heroes/Sculptor/beryl/icons/beryl_w_speed.dds",
  heal = "Heroes/Sculptor/beryl/icons/beryl_w_heal.dds",
  attack = "Heroes/Sculptor/beryl/icons/beryl_w_attack.dds",
}
W.aimMod = nUtil.SPID( "modifier_Beryl_Q_Aim" )
W.localizedGroup = nUtil.SPID( "beryl" )
W.localizedName = nUtil.ToGUID( "0x4d5a0010" )
W.localizedDescription = nUtil.ToGUID( "0x4d5a0011" )
W.localizedShortDescription = nUtil.ToGUID( "0x4d5a0012" )
W.me = nUtil.SPID( "ability_Beryl_W_Aura" )
nAbility.RegisterAbility( "ability_Beryl_W_Aura" )

-- the aura each caster drops now, a place in W.order
beryl_stance = beryl_stance or {}
W.Stance = function( caster ) return beryl_stance[ tostring( caster ) ] or 1 end
-- the crystals on her arms glow in that aura's colour, for everyone to see (Muzzy, 2026-12-31). They are parts of her body
-- (mod.json body, art/gauntlet_colours.py): the teal ones for where no script runs, and one set per aura
W.crystals = { speed = nUtil.SPID( "beryl_crystals_speed" ), heal = nUtil.SPID( "beryl_crystals_heal" ), attack = nUtil.SPID( "beryl_crystals_attack" ) }
W.crystalsTeal = nUtil.SPID( "beryl_crystals_teal" )
beryl_arms = beryl_arms or {}
W.Arms = function( me, t )
  local w, key = ability_Beryl_W_Aura, tostring( me )
  local now, had = w.order[ w.Stance( me ) ], beryl_arms[ key ]
  if had ~= nil and had.aura == now and t >= had.at and t - had.at < 3 then return end  -- again now and then: someone's game may still have been loading
  beryl_arms[ key ] = { aura = now, at = t }
  nGameObject.SetMaterialOnOrOff( me, w.crystals[ now ], true )
  nGameObject.SetMaterialOnOrOff( me, w.crystalsTeal, false )
  for _, aura in ipairs( w.order ) do
    if aura ~= now then nGameObject.SetMaterialOnOrOff( me, w.crystals[ aura ], false ) end
  end
end
W.Rank = function( caster ) return math.max( 1, nAbility.GetAbilityRank( caster, ability_Beryl_W_Aura.me ) or 1 ) end

W[ nAbilityFns.TranslateToken ] = function( p )
  local w = ability_Beryl_W_Aura
  p.translatedToken = 0
  if p.token == "heal" then
    p.translatedToken = nAbility.GetRankedValue( w.heal, p.rank )
  elseif p.token == "addHeal" then
    p.translatedToken = nAttribute.GetAttributeValue( p.myObjectID, nAttributeType.Power ) * w.healCoefficient
  elseif p.token == "carried" then
    p.translatedToken = w.carried
  elseif type( w[ p.token ] ) == "table" then
    p.translatedToken = nAbility.GetRankedValue( w[ p.token ], p.rank ) * 100
  end
  return p.translatedToken
end
-- the icon has the colour of the next pillar (beryl_shown: modifier_Beryl_Q_Aim, on her own screen)
W[ nAbilityFns.GetIcon ] = function( p )
  local w = ability_Beryl_W_Aura
  return w.icons[ beryl_shown or "speed" ] or w.icon
end

W[ nAbilityFns.Tick ] = function( p )
  local w, me = ability_Beryl_W_Aura, p.myObjectID
  if not nAbility.PayCooldownAndMana( false, true ) then return false end
  local now = w.Stance( me ) % #w.order + 1
  beryl_stance[ tostring( me ) ] = now
  local aura = w.order[ now ]
  w.Arms( me, nGameSimulator.GetGameTime() )
  local aim = nModifier.GetFirstModifierByGUID( me, w.aimMod )
  if aim ~= nil and aim ~= kObjIDNone then
    nAbility.SendMessageToClientAbility( aim, { eventID = "aura_" .. aura, forcefieldObject = me, forcefieldLocation = nGameObject.GetPosition( me ) } )
  end
  -- no flash here: that glow never ends by itself and piled up on her. Her ring (modifier_Beryl_Passive) shows the new colour
end
