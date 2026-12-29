-- Branson W, Sentinel & Sanctum. A tap swaps shields, holding is Bulwark. The match never sees a key come up, so the launcher
-- sends one more W when the held key is let go (modifier_Branson_Passive, M.Key). (No launcher help: press again to let go.)
-- It must arrive also while he is stunned, or down and up would swap places: requiresAgent = false, no CanUse.
ability_Branson_W_Shields = nAbility.create()
local W = ability_Branson_W_Shields

-- ===== values to play with =====
W.tap = 0.25                                 -- let go sooner than this = a tap; Bulwark starts 0.05 s later
W.block = { 0.50, 0.55, 0.60, 0.65, 0.70 }   -- of the held shield's damage type
W.blockCharged = 0.10                        -- + this much of it at 100 charge
W.taunt = { 1.2, 1.4, 1.6, 1.8, 2 }          -- as Rammus [M]. Seconds the taunt lasts, and so how long he can hold it: letting go or a stun ends both [M]
W.radius = { 8 }                             -- the taunt's reach
W.immune = 6                                 -- seconds after a taunt ended until the same enemy can be taunted again
W.frontLong, W.frontWide = 5, 1.5            -- a tap also hits what stands in front of him: this many metres long, this far to each side (a shield's width) [M]
W.frontSlow = { 0.30, 0.50 }                 -- swapped to Sentinel: slows this much, at 0 and at 100 charge ...
W.frontSlowLasts = 1.5                       -- ... for this many seconds
W.frontSilence = { 0.5, 1 }                  -- swapped to Sanctum: silences this many seconds, at 0 and at 100 charge
W.frontAgain = 6                             -- seconds until a tap can slow or silence the same enemy again (W has no cooldown, so this stops spamming)
W.slow = 0.15                                -- he walks this much slower
-- ===============================

W.cooldown = { 0 }
W.charges = 3                         -- while he holds, damage of the held type builds this many times the charge [M]
W.interfaceType = nAbilityInterfaceType.SelfCast
W.castType = nAbilityCastType.Self
W.castOnTopFlags = nCastOnTopFlags.CastOnTop
W.cooldownType = nCooldownType.Manual
W.descriptors = nBit.Or( nDescriptors.DoesNotGenerateAbilityUsedCallback, nDescriptors.IgnoreSilence )   -- a key let go while silenced must be heard
W.hasteCoefficient = 0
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
  elseif p.token == "slowA" then p.translatedToken = w.frontSlow[ 1 ] * 100
  elseif p.token == "slowB" then p.translatedToken = w.frontSlow[ 2 ] * 100
  elseif p.token == "slowLasts" then p.translatedToken = w.frontSlowLasts
  elseif p.token == "silenceA" then p.translatedToken = w.frontSilence[ 1 ]
  elseif p.token == "silenceB" then p.translatedToken = w.frontSilence[ 2 ]
  elseif p.token == "charges" then p.translatedToken = w.charges
  elseif p.token == "again" then p.translatedToken = w.frontAgain
  elseif p.token == "immune" then p.translatedToken = w.immune
  elseif p.token == "taunt" then p.translatedToken = nAbility.GetRankedValue( w.taunt, p.rank ) end
  return p.translatedToken
end
W[ nAbilityFns.GetIcon ] = function( p )
  return ability_Branson_W_Shields.icons[ branson_held or 1 ]
end
W[ nAbilityFns.Tick ] = function( p )
  if not nAbility.PayCooldownAndMana( false, true ) then return false end
  modifier_Branson_Passive.Key( modifier_Branson_Passive.State( p.myObjectID ), "w", p.rank )
end
