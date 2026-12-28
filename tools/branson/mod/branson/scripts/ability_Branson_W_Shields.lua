-- Branson W, Sentinel & Sanctum. A tap swaps shields, holding is Bulwark. The match never sees a key come up, so the launcher
-- sends one more W when the held key is let go (modifier_Branson_Passive, M.Key). (No launcher help: press again to let go.)
-- It must arrive also while he is stunned, or down and up would swap places: requiresAgent = false, no CanUse.
ability_Branson_W_Shields = nAbility.create()
local W = ability_Branson_W_Shields

-- ===== values to play with =====
W.tap = 0.35                                 -- let go sooner than this = a tap
W.longest = 2.5                              -- Bulwark ends by itself after this many seconds
W.block = { 0.50, 0.55, 0.60, 0.65, 0.70 }   -- of the held shield's damage type
W.heal = { 0.20, 0.225, 0.25, 0.275, 0.30 }  -- of what Bulwark blocked, as Health
W.taunt = { 1, 1.2, 1.4, 1.6, 1.8 }          -- seconds
W.radius = { 8 }                             -- the taunt's reach
W.immune = 6                                 -- seconds after a taunt ended until the same enemy can be taunted again
W.burst = { 40, 65, 90, 115, 140 }           -- letting go hits everyone in the taunt's reach, the held shield's type ...
W.damageCoefficient = 0.4                    -- ... + this much of his Power
W.burstBlocked = 0.25                        -- ... + this part of what Bulwark blocked
W.burstAgain = 6                             -- seconds until the same enemy can be hit by it again (W has no cooldown)
W.slow = 0.4                                 -- he walks this much slower
-- ===============================

W.cooldown = { 0 }
W.interfaceType = nAbilityInterfaceType.SelfCast
W.castType = nAbilityCastType.Self
W.castOnTopFlags = nCastOnTopFlags.CastOnTop
W.cooldownType = nCooldownType.Manual
W.descriptors = nDescriptors.DoesNotGenerateAbilityUsedCallback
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
  if p.token == "block" or p.token == "heal" then p.translatedToken = nAbility.GetRankedValue( w[ p.token ], p.rank ) * 100
  elseif p.token == "burst" then p.translatedToken = nAbility.GetRankedValue( w.burst, p.rank )
  elseif p.token == "addDamage" then p.translatedToken = nAttribute.GetAttributeValue( p.myObjectID, nAttributeType.Power ) * w.damageCoefficient
  elseif p.token == "blocked" then p.translatedToken = w.burstBlocked * 100
  elseif p.token == "again" then p.translatedToken = w.burstAgain
  elseif p.token == "immune" then p.translatedToken = w.immune
  else  -- the game rounds a number in a text, so 1.8 is written as 1 and 8
    local tenths = string.sub( p.token, -6 ) == "Tenths"
    local name = tenths and string.sub( p.token, 1, -7 ) or p.token
    local v = name == "taunt" and nAbility.GetRankedValue( w.taunt, p.rank ) or name == "longest" and w.longest
    if not v then return 0 end
    local all = math.floor( v * 10 + 0.5 )
    p.translatedToken = tenths and all % 10 or math.floor( all / 10 )
  end
  return p.translatedToken
end
W[ nAbilityFns.GetIcon ] = function( p )
  return ability_Branson_W_Shields.icons[ branson_held or 1 ]
end
W[ nAbilityFns.Tick ] = function( p )
  if not nAbility.PayCooldownAndMana( false, true ) then return false end
  modifier_Branson_Passive.Key( modifier_Branson_Passive.State( p.myObjectID ), "w", p.rank )
end
