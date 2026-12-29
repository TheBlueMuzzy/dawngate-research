-- Branson R, Ironclad Retribution. Held: he spins with both shields out, burning charge. Let go: double hook, then what is left blasts.
-- Down and up arrive like W's (see there), so it also has to work while he is stunned.
ability_Branson_R_Spin = nAbility.create()
local R = ability_Branson_R_Spin

-- ===== values to play with =====
R.needs = 100                         -- charge to start: all of it, so charge may fill quickly without R being up all the time [M]
R.drain = 12.5                        -- charge per second: 100 lasts 8 s
R.every = 0.5                         -- seconds between hits
R.damage = { 1.0, 1.6, 2.2 }          -- per charge burned, of EACH type
R.damageCoefficient = 0.006           -- + this much of his Power per charge, of each type
R.blastTimes = 1.2                    -- the blast, per charge, against the spin
R.radius = { 17, 17, 17 }             -- the spin and the hook [M: 19.9 was a little too big] (make.js: SPIN, the length of the chains)
R.blastRadius = 17
R.speed = 0.25                        -- he moves this much faster
R.shred = 0.05                        -- Armor and Magic Resistance lost per hit
R.shredMost = 0.25
R.shredStays = 3
R.heals = { 0.20, 0.30, 0.40 }        -- 100 charge spent spinning gives this part of his missing Health back, while an enemy is in the spin [M: the big heal is here]
R.hookTime = 0.25                     -- the shields coming back in; the blast follows
-- ===============================

R.cooldown = { 0 }
R.interfaceType = nAbilityInterfaceType.SelfCast
R.castType = nAbilityCastType.Self
R.castOnTopFlags = nCastOnTopFlags.CastOnTop
R.cooldownType = nCooldownType.Manual
R.descriptors = nBit.Or( nDescriptors.IsAoE, nDescriptors.IsPhysicalDamage, nDescriptors.IgnoreSilence )   -- a key let go while silenced must be heard; M.Key doesn't start a spin then
R.hasteCoefficient = 0
R.requiresAgent = false
R.allowsMovement = true
R.faceTargetOnCreate = false
R.icon = "Heroes/Sculptor/branson/icons/branson_r.dds"
R.darkIcon = "Heroes/Sculptor/branson/icons/branson_r_dark.dds"
R.localizedGroup = nUtil.SPID( "branson" )
R.localizedName = nUtil.ToGUID( "0x4d5b000a" )
R.localizedDescription = nUtil.ToGUID( "0x4d5b000b" )
R.localizedShortDescription = nUtil.ToGUID( "0x4d5b000c" )
R.me = nUtil.SPID( "ability_Branson_R_Spin" )
nAbility.RegisterAbility( "ability_Branson_R_Spin" )

R[ nAbilityFns.TranslateToken ] = function( p )
  local r = ability_Branson_R_Spin
  p.translatedToken = 0
  if p.token == "perCharge" then
    p.translatedToken = nAbility.GetRankedValue( r.damage, p.rank ) * 100
  elseif p.token == "addDamage" then
    p.translatedToken = nAttribute.GetAttributeValue( p.myObjectID, nAttributeType.Power ) * r.damageCoefficient * 100
  elseif p.token == "blast" then p.translatedToken = ( r.blastTimes - 1 ) * 100
  elseif p.token == "shred" then p.translatedToken = r.shredMost * 100
  elseif p.token == "heals" then p.translatedToken = nAbility.GetRankedValue( r.heals, p.rank ) * 100
  elseif p.token == "needs" then p.translatedToken = r.needs end
  return p.translatedToken
end
R[ nAbilityFns.GetIcon ] = function( p )
  local r = ability_Branson_R_Spin
  return branson_ready and r.icon or r.darkIcon
end
R[ nAbilityFns.Tick ] = function( p )
  if not nAbility.PayCooldownAndMana( false, true ) then return false end
  modifier_Branson_Passive.Key( modifier_Branson_Passive.State( p.myObjectID ), "r", p.rank )
end
