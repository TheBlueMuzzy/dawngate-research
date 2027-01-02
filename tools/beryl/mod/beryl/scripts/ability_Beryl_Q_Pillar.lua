-- Beryl Q: slam a pillar. This file holds the numbers to play with; the pillar itself is modifier_Beryl_Q_Pillar.
-- Distances are metres (the sketch's units / 34). Tables are per rank. From notes/new-shaper/BERYL.md, 2026-12-26.
require( "Abilities!ability_Beryl_W_Aura.lua" )
ability_Beryl_Q_Pillar = nAbility.create()
local Q = ability_Beryl_Q_Pillar

-- ===== values to play with =====
Q.range = { 20.6 }            -- how far away she can drop one
Q.radius = { 7 }              -- landing: enemies this close are hit. Keep it the same as blastRadius
Q.damage = { 30, 45, 60, 75, 90 }
Q.hitFlash = true             -- the stone burst on every enemy the landing hits (the hit sound once per landing)
Q.slamSize = 60               -- the landing's dust, in % of Enforcer's: 40, 60, 80 or 100 (mod.json effects)
Q.rockSize = 60               -- the stone bursts, in %: 40, 60, 80 or 100
Q.landSound = 4               -- on every landing (a hit adds Renzo's stone crack): 4 Renzo's basic attack hit, light; 1 stone crack (Renzo's E), 2 Sakari's block growing, 3 a soft heavy thump (King of Masks' pod)
Q.rockBursts = 5              -- the same stone bursts around the pillar on every landing, hit or not: how many
Q.rockBurstRadius = 3.2       -- and how far from its middle
Q.damageCoefficient = 0.15    -- + this much of her Power
Q.monsterTimes = 2            -- neutral monsters take this many times the landing, Power part too, so that she can jungle. Not minions or workers: her lane stays the same (DECIDED 2027-01-01)
Q.refill = { 10, 9, 8, 7, 6 } -- seconds per pillar, one at a time, Haste shortens it
Q.held = { 2, 2, 3, 4, 5 }    -- ready to drop: the bar under her health
Q.standing = { 2, 2, 3, 4, 5 } -- the same as held (DECIDED). Most at once: over it, the oldest goes
Q.cooldown = { 1.5 }          -- between two casts (DECIDED), from one press to the next. Haste does NOT shorten it (DECIDED 2026-12-31)
Q.castTime = 0.25
Q.fallTime = 0.25             -- the warning: the ring shows and the pillar falls this long, then it hits
Q.fallHeight = 14             -- it starts this high up; higher is above the screen and only makes it faster
Q.lifespan = { 5, 8, 10, 12, 15 } -- seconds a pillar stands (DECIDED)
Q.warnTime = 3                -- its last seconds: the crystal shakes harder and harder, the boosters burn, the flame shrinks. 0 = no warning, 3 at most (the animation's length: art/anims.js)
Q.launchTime = 0.7            -- then it flies up and away: the seconds until it is out of sight (the animation's length)
Q.flameStep = 0.4             -- the flame gets one size smaller this often
Q.flameEnd = 0.15             -- its size at the very end, 1 = as always
Q.crystalRadius = 2.25        -- how wide it looks (DECIDED)
Q.wallRadius = 2.7            -- the wall: 2.55 and less is no wall for the game (DECIDED)
Q.pushRadius = 2.7            -- who gets moved out of the wall when it lands: only those standing in it
Q.auraRadius = 10             -- the aura, the big ring (DECIDED, was 7): 5 to 14, whole metres (the drawn sizes, mod.json effects)
Q.blastRadius = 7             -- the small blue ring: where the landing and Shatter hurt and stun (DECIDED). 5 to 14, whole metres
Q.blastStrength = 25          -- how strong the small ring draws, in %: 25, 50, 75 or 100
Q.ringStrength = 100          -- how strong the ring draws, in %: 50, 75 or 100 (mod.json effects)
Q.flames = true               -- the aether flames around the ring
Q.face = 0                    -- degrees: which side of the pillar the camera sees
Q.glow = true                 -- the healing effect on the crystal, in the aura's colour (DECIDED: on, blue = speed)
-- the auras and their numbers: ability_Beryl_W_Aura
Q.apart = 7.4                 -- never closer to her other pillars, middle to middle (the aiming: modifier_Beryl_Q_Aim)
Q.auraStays = 1.5             -- seconds after leaving the circle
-- ===============================

Q.interfaceType = nAbilityInterfaceType.TerrainPoint
Q.castType = nAbilityCastType.Circle
Q.cooldownType = nCooldownType.Manual
Q.revealType = nAbilityRevealType.Always
Q.descriptors = nBit.Or( nDescriptors.IsAoE, nDescriptors.IsPhysicalDamage )
Q.hasteCoefficient = 0    -- the gap between casts: no Haste
Q.refillHaste = 0.5       -- the refill: the tanks' number
-- the game's own Haste rule for cooldowns. Asking the game for the finished percent gave 0 in her scripts (hosttest/haste.lua)
-- the game's search also finds whoever only touches the circle with their body (up to 1.5 m more).
-- The small blue ring must be true (DECIDED), so her hits ask this too: who stands with their middle inside it
Q.Inside = function( spot, who, radius )
  local at = nGameObject.GetPosition( who )
  local dx, dy = at.x - spot.x, at.y - spot.y
  return dx * dx + dy * dy <= radius * radius
end
-- neutral monsters: the small ones of a camp, its big one (ObjectiveMedium), Parasite (ObjectiveMajor)
Q.IsMonster = function( who )
  local kind = nGameObject.GetNPCType( who )
  return kind == nNPCType.Creep or kind == nNPCType.ObjectiveMinor or kind == nNPCType.ObjectiveMedium or kind == nNPCType.ObjectiveMajor
end
Q.Hasted = function( who, seconds )
  return seconds / ( 1 + ability_Beryl_Q_Pillar.refillHaste * nAttribute.GetAttributeValue( who, nAttributeType.Haste ) / 100 )
end
Q.shouldPursue = true
-- she keeps walking while she casts (like placing a ward). Read once when a match loads: not live
Q.requiresAgent = false
Q.allowsMovement = true
Q.faceTargetOnCreate = false
Q.icon = "Heroes/Sculptor/beryl/icons/beryl_q.dds"
Q.localizedGroup = nUtil.SPID( "beryl" )
Q.localizedName = nUtil.ToGUID( "0x4d5a0001" )
Q.localizedDescription = nUtil.ToGUID( "0x4d5a0002" )
Q.localizedShortDescription = nUtil.ToGUID( "0x4d5a0003" )
Q.animationState = nUtil.SPID( "sculptor_q_attack" )
Q.pillarMod = nUtil.SPID( "modifier_Beryl_Q_Pillar" )
Q.heldMod = nUtil.SPID( "modifier_Beryl_Q_Held" )
nAbility.RegisterAbility( "ability_Beryl_Q_Pillar" )

-- the numbers in the tooltip
Q[ nAbilityFns.TranslateToken ] = function( p )
  local q = ability_Beryl_Q_Pillar
  p.translatedToken = 0
  if p.token == "damage" or p.token == "held" or p.token == "standing" then
    p.translatedToken = nAbility.GetRankedValue( q[ p.token ], p.rank )
  elseif p.token == "addDamage" then
    p.translatedToken = nAttribute.GetAttributeValue( p.myObjectID, nAttributeType.Power ) * q.damageCoefficient
  elseif p.token == "monsters" then
    p.translatedToken = q.monsterTimes * 100  -- "take 200% damage"
  elseif p.token == "refill" then
    p.translatedToken = q.Hasted( p.myObjectID, nAbility.GetRankedValue( q.refill, p.rank ) )
  elseif p.token == "lifespan" then
    p.translatedToken = nAbility.GetRankedValue( q.lifespan, p.rank )
  end
  return p.translatedToken
end

-- where her pillars are or are coming down: { caster, pos }. The pillar adds itself when it starts to fall
beryl_spots = beryl_spots or {}

-- The match's own check of the gap. The aiming already keeps it, but it knows a pillar only once that one falls, so
-- two quick casts could land on one spot. Too close = the nearest place around that pillar that is far enough from all.
Q.FreeSpot = function( caster, want, facing )
  local q = ability_Beryl_Q_Pillar
  local function nearest( at )
    local spot, far = nil, q.apart - 0.05
    for _, s in ipairs( beryl_spots ) do
      local dx, dy = at.x - s.pos.x, at.y - s.pos.y
      local this = math.sqrt( dx * dx + dy * dy )
      if s.caster == caster and this < far then spot, far = s.pos, this end
    end
    return spot
  end
  local near = nearest( want )
  if near == nil then return want end
  local dx, dy = want.x - near.x, want.y - near.y
  if dx * dx + dy * dy < 0.01 then dx, dy = facing.x, facing.y end
  local way = math.atan2( dy, dx )
  local second
  for step = 0, 12 do
    for side = 1, -1, -2 do
      local turn = way + side * step * math.pi / 12
      local at = nVector.create( near.x + q.apart * math.cos( turn ), near.y + q.apart * math.sin( turn ), want.z )
      if nearest( at ) == nil then
        second = second or at
        local found, free = nLocomotion.GetClosestPosition( caster, at )
        if found and free ~= nil and nVector.distance( free, at ) < 1 then return at end  -- open ground
      end
    end
  end
  return second or want
end

-- when each caster last cast. The game reads Q.cooldown once per match; this check follows a live edit of it too
beryl_cast = beryl_cast or {}

Q[ nAbilityFns.CanUse ] = function( p )
  local last = beryl_cast[ tostring( p.myObjectID ) ]
  if last ~= nil then
    if nGameSimulator.GetGameTime() - last < ability_Beryl_Q_Pillar.cooldown[ 1 ] - 0.03 then return false end
  end
  p.heldID = nModifier.GetFirstModifierByGUID( p.myObjectID, ability_Beryl_Q_Pillar.heldMod )
  return p.heldID ~= nil and p.heldID ~= kObjIDNone and nModifier.GetStackCount( p.heldID ) > 0
end

Q[ nAbilityFns.Tick ] = function( p )
  local q = ability_Beryl_Q_Pillar
  nGameObject.SetAnimationState( p.myObjectID, q.animationState )
  -- paid first: she walks while she casts, so the game would let the next cast start during this one
  if not nAbility.PayCooldownAndMana( false, true ) then return false end
  beryl_cast[ tostring( p.myObjectID ) ] = nGameSimulator.GetGameTime()
  p.heldID = nModifier.GetFirstModifierByGUID( p.myObjectID, q.heldMod )
  if p.heldID ~= nil and p.heldID ~= kObjIDNone then nModifier.DecrementStackCount( p.heldID ) end
  local stance = ability_Beryl_W_Aura.Stance( p.myObjectID )  -- the aura W shows at the press
  nThread.WaitForXSeconds( q.castTime, p.snapshot )
  p.modParams = nTable.CreateTable()
  nTable.SetTableValue( p.modParams, "pillarPosition", q.FreeSpot( p.myObjectID, p.targetPosition, nGameObject.GetFacing( p.myObjectID ) ) )
  nTable.SetTableValue( p.modParams, "stance", stance )
  nModifier.RequestModifier( p.myObjectID, p.myObjectID, q.pillarMod, p.snapshot, p.rank, kZeroVector, p.modParams )
end
