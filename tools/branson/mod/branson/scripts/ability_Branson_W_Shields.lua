-- Branson W, Sentinel & Sanctum. A tap swaps shields, holding is Bulwark. The match never sees a key come up, so the launcher
-- sends one more W when the held key is let go (modifier_Branson_Passive, M.Key). (No launcher help: press again to let go.)
-- It must arrive also while he is stunned, or down and up would swap places: requiresAgent = false, no CanUse.
ability_Branson_W_Shields = nAbility.create()
local W = ability_Branson_W_Shields

-- ===== values to play with =====
W.tap = 0.25                                 -- let go sooner than this = a tap; Bulwark starts 0.05 s later
W.block = { 0.50, 0.55, 0.60, 0.65, 0.70 }   -- of the held shield's damage type
W.blockCharged = 0.10                        -- + this much of it at 100 charge
W.taunt = { 1.4, 1.6, 1.8, 2, 2.2 }        -- as Rammus [M]. Seconds the taunt lasts, and so how long he can hold it: letting go or a stun ends both [M]
W.tauntCharged = 0.8                         -- + this many seconds at 100 charge, by the charge he has when it starts [M]. taunt + this + 0.3 must stay under 3.5 (M.holds.w)
W.radius = { 8 }                             -- the taunt's reach
W.slow = 0.15                                -- he walks this much slower
-- ===============================

W.cooldown = { 8, 7, 6, 5, 4 }        -- only after a hold, from its end on, and then for the swap too [M]. A tap has none (endBulwark)
W.charges = 3                         -- while he holds, damage of the held type builds this many times the charge [M]
W.interfaceType = nAbilityInterfaceType.SelfCast
W.castType = nAbilityCastType.Self
W.castOnTopFlags = nCastOnTopFlags.CastOnTop
W.cooldownType = nCooldownType.Manual
W.descriptors = nBit.Or( nDescriptors.DoesNotGenerateAbilityUsedCallback, nDescriptors.IgnoreSilence )   -- a key let go while silenced must be heard
W.hasteCoefficient = 0.5              -- as Q and E
W.requiresAgent = false
W.allowsMovement = true
W.faceTargetOnCreate = false
W.icons = { "Heroes/Sculptor/branson/icons/branson_w_sentinel.dds", "Heroes/Sculptor/branson/icons/branson_w_sanctum.dds" }
W.icon = W.icons[ 1 ]
W.localizedGroup = nUtil.SPID( "branson" )
W.localizedName = nUtil.ToGUID( "0x4d5b0007" )
W.localizedDescription = nUtil.ToGUID( "0x4d5b0008" )
W.localizedShortDescription = nUtil.ToGUID( "0x4d5b0009" )
W.me = nUtil.SPID( "ability_Branson_W_Shields" )
nAbility.RegisterAbility( "ability_Branson_W_Shields" )

W[ nAbilityFns.TranslateToken ] = function( p )
  local w = ability_Branson_W_Shields
  p.translatedToken = 0
  if p.token == "block" then p.translatedToken = nAbility.GetRankedValue( w[ p.token ], p.rank ) * 100
  elseif p.token == "more" then p.translatedToken = w.blockCharged * 100
  elseif p.token == "charges" then p.translatedToken = w.charges
  elseif p.token == "longer" then p.translatedToken = w.tauntCharged
  elseif p.token == "taunt" then p.translatedToken = nAbility.GetRankedValue( w.taunt, p.rank ) end
  return p.translatedToken
end
W[ nAbilityFns.GetIcon ] = function( p )
  return ability_Branson_W_Shields.icons[ branson_held or 1 ]
end
W[ nAbilityFns.Tick ] = function( p )
  -- no PayCooldownAndMana: it starts the cooldown at every press, also a tap (seen in hosttest/stay). endBulwark sets it, as Q does its own
  modifier_Branson_Passive.Key( modifier_Branson_Passive.State( p.myObjectID ), "w", p.rank )
end
