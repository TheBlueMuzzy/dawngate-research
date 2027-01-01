-- Branson R, Ironclad Retribution. Held: he spins with both shields out, burning charge. Let go: double hook, then what is left blasts.
-- Down and up arrive like W's (see there), so it also has to work while he is stunned.
ability_Branson_R_Spin = nAbility.create()
local R = ability_Branson_R_Spin

-- ===== values to play with =====
R.needs = 100                         -- charge to start: all of it, so charge may fill quickly without R being up all the time [M]
R.drain = 25                          -- charge per second: 100 lasts 4 s [M 2026-12-30: "4 sec max of spinning", was 8]
R.every = 0.5                         -- seconds between hits
-- the spin is there to heal and shred, its damage is small; the blast is the big one [M]. All of EACH type, so twice this in all.
-- Power counts as a fixed %, the charge does the scaling [M]: a blast with 50 charge and 100 Power at rank 3 = 50 x 4.4 + 60 = 280
R.damage = { 5, 7.5, 10 }             -- one hit of the spin
R.damageCoefficient = 0.025           -- + this much of his Power
R.blast = { 1.1, 1.65, 2.2 }          -- the blast, per charge left
R.blastCoefficient = 0.3              -- + this much of his Power, however much charge is left
R.heals = { 0.4, 0.5333, 0.6667 }     -- every charge burned heals this % of his max Health, enemy near or not: all 100 = 40 / 53 / 67% [M: "66% (2/3rds)", percent only]
R.radius = { 17, 17, 17 }             -- the spin and the hook [M: 19.9 was a little too big] (make.js: SPIN, the length of the chains)
R.blastRadius = 8                     -- close to him only [M]: as far as Petrus's spin (make.js: BURST)
R.hookWide = 6                        -- the shields coming home catch this far to each side: twice Q's [M]. The rest of the catch is Q's
R.slow = 0.15                         -- he moves this much slower, as with W held [M: "15% slower is good"; was 25% faster]
R.shred = 0.25 / 8                    -- Armor and Magic Resistance lost per hit: all of it only with the 8th, at 3.5 s, with ~12 charge left [M: hold = more shred, let go = bigger burst]
R.shredMost = 0.25
R.shredStays = 3
R.hookTime = 0.25                     -- from letting go to the blast: the shields need 0.15 s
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
  local power = nAttribute.GetAttributeValue( p.myObjectID, nAttributeType.Power )
  if p.token == "spin" then p.translatedToken = nAbility.GetRankedValue( r.damage, p.rank ) * 2                   -- one hit, both types together
  elseif p.token == "addSpin" then p.translatedToken = power * r.damageCoefficient * 2
  elseif p.token == "blast" then p.translatedToken = nAbility.GetRankedValue( r.blast, p.rank ) * 2                    -- per charge
  elseif p.token == "blastAll" then p.translatedToken = nAbility.GetRankedValue( r.blast, p.rank ) * 2 * r.needs
  elseif p.token == "slow" then p.translatedToken = r.slow * 100
  elseif p.token == "addBlast" then p.translatedToken = power * r.blastCoefficient * 2
  elseif p.token == "healsAll" then p.translatedToken = nAbility.GetRankedValue( r.heals, p.rank ) * nGameObject.GetMaxHitPoints( p.myObjectID )
  elseif p.token == "shred" then p.translatedToken = r.shredMost * 100
  elseif p.token == "heals" then p.translatedToken = nAbility.GetRankedValue( r.heals, p.rank )
  elseif p.token == "healsFull" then p.translatedToken = nAbility.GetRankedValue( r.heals, p.rank ) * r.needs
  elseif p.token == "longest" then p.translatedToken = r.needs / r.drain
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
