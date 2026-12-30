-- Branson R, Ironclad Retribution. Held: he spins with both shields out, burning charge. Let go: double hook, then what is left blasts.
-- Down and up arrive like W's (see there), so it also has to work while he is stunned.
ability_Branson_R_Spin = nAbility.create()
local R = ability_Branson_R_Spin

-- ===== values to play with =====
R.needs = 100                         -- charge to start: all of it, so charge may fill quickly without R being up all the time [M]
R.drain = 25                          -- charge per second: 100 lasts 4 s [M 2026-12-30: "4 sec max of spinning", was 8]
R.every = 0.5                         -- seconds between hits
-- the spin is there to heal, move and shred, its damage is small; the blast is the big one [M]. All per charge, damage of EACH type
R.damage = { 0.4, 0.6, 0.8 }          -- the spin, per charge burned
R.damageCoefficient = 0.002           -- + this much of his Power
R.blast = { 1.5, 2.25, 3 }            -- the blast, per charge left
R.blastCoefficient = 0.0075
R.heals = { 0.4, 0.5333, 0.6667 }     -- every charge burned heals this % of his max Health, enemy near or not: all 100 = 40 / 53 / 67% [M: "66% (2/3rds)", percent only]
R.radius = { 17, 17, 17 }             -- the spin and the hook [M: 19.9 was a little too big] (make.js: SPIN, the length of the chains)
R.blastRadius = 17
R.speed = 0                           -- he moves this much faster: not any more [M 2026-12-30: "i dont want it anymore. i am nerfing it a little"; was 25%]
R.shred = 0.25 / 8                    -- Armor and Magic Resistance lost per hit: all of it only with the 8th, at 3.5 s, with ~12 charge left [M: hold = more shred, let go = bigger burst]
R.shredMost = 0.25
R.shredStays = 3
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
  local power = nAttribute.GetAttributeValue( p.myObjectID, nAttributeType.Power )
  if p.token == "spin" then p.translatedToken = nAbility.GetRankedValue( r.damage, p.rank ) * 200                 -- for 100 charge, both types together
  elseif p.token == "addSpin" then p.translatedToken = power * r.damageCoefficient * 200
  elseif p.token == "blast" then p.translatedToken = nAbility.GetRankedValue( r.blast, p.rank ) * 200
  elseif p.token == "addBlast" then p.translatedToken = power * r.blastCoefficient * 200
  elseif p.token == "healsAll" then p.translatedToken = nAbility.GetRankedValue( r.heals, p.rank ) * nGameObject.GetMaxHitPoints( p.myObjectID )
  elseif p.token == "shred" then p.translatedToken = r.shredMost * 100
  elseif p.token == "heals" then p.translatedToken = nAbility.GetRankedValue( r.heals, p.rank )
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
