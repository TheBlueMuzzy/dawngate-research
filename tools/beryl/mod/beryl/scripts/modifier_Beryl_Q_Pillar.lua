-- One pillar: the warning ring while it falls, the landing hit, wall + crystal, its circle and looks, the blast when it goes.
-- Lives on Beryl (one per pillar) and outlasts her death. Numbers: ability_Beryl_Q_Pillar.
require( "Abilities!ability_Beryl_Q_Pillar.lua" )
modifier_Beryl_Q_Pillar = nAbility.create()
local P = modifier_Beryl_Q_Pillar
P.deactivationType = nDeactivationType.OnAgentDestroyed
P.wall = nUtil.GetAsset( "Ability_SnowQueen_Forcefield.Noun" )
P.wallOwnRadius = 3.8      -- Sakari's wall at size 1
-- our own model, one per aura in its colour (mod.json, models), and its own animations (art/anims.js); standing still is its idle
P.crystals = {}
for _, aura in ipairs( { "speed", "heal", "attack" } ) do
  P.crystals[ aura ] = { noun = nUtil.GetAsset( "beryl_pillar_" .. aura .. ".Noun" ), shake = nUtil.SPID( "beryl_pillar_" .. aura .. "_shake" ), launch = nUtil.SPID( "beryl_pillar_" .. aura .. "_launch" ) }
end
P.crystalOwnRadius = 2.37  -- so that its boosters reach the wall's edge
P.aimMod = nUtil.SPID( "modifier_Beryl_Q_Aim" )
P.landEffect = nUtil.GetAsset( "SnowQueen_passive_crystal_respawn_effect.ServerEventDef" )
P.hitEffect = nUtil.GetAsset( "sculptor_earthShock_impact_effect.ServerEventDef" )  -- the stone of Renzo's E
-- the full-size, loud landing (Enforcer's leap, made for 7.36 m) is KEPT FOR HIS E, the explosion:
-- enforcer_default_e_aoe_ground_impact_effect.ServerEventDef
P.breakSeconds = 2
P.dropNoun = nUtil.GetAsset( "Ability_Fireball.Noun" )  -- the unseen thing the crystal rides down on
-- the effects named beryl_ are our own copies (mod.json, effects): silent, coloured, and drawn with a radius of 5 to 14 m
local function own( name ) return nUtil.GetAsset( name .. ".ServerEventDef" ) end
local function percent( name, size ) return own( name .. "_" .. size ) end
local function sized( name, circle ) return own( name .. "_" .. circle .. "m" ) end
-- her R makes the rings bigger for a while: { circle, blast, stronger, till } per caster
beryl_big = beryl_big or {}
P.Circle = function( caster )
  local big = beryl_big[ tostring( caster ) ]
  if big ~= nil and nGameSimulator.GetGameTime() < big.till then return big.circle, big.stronger, big.blast or ability_Beryl_R_Slam.blast end
  return ability_Beryl_Q_Pillar.auraRadius, 1, ability_Beryl_Q_Pillar.blastRadius
end
-- what a standing pillar shows, by its aura: our own ring and the flames around it (mod.json, art/effects.js), a small blue ring for the blast and,
-- if Q.glow, the healing glow on the crystal. ring = it stays as it is to the end; the glow shrinks.
-- every = seconds between replays (they are short); under = seconds the last one stays below the new one
P.glows = { speed = "beryl_glow_speed", heal = "beryl_glow_heal", attack = "beryl_glow_attack" }
P.Looks = function( aura, circle, blast )
  local looks = {
    { ring = true, effect = own( "beryl_rune_" .. aura .. "_" .. circle .. "m" ), every = 99, under = 0.5 },
    { ring = true, effect = own( "beryl_ring_speed_" .. blast .. "m_" .. ability_Beryl_Q_Pillar.blastStrength ),
      every = 7.5, under = 0.5 },
  }
  if ability_Beryl_Q_Pillar.flames then
    -- during R up to five big rings lie over each other: the faint flames, or the ground is all light (DECIDED: she must see)
    local kind = circle > ability_Beryl_Q_Pillar.auraRadius and "beryl_own_" or "beryl_flames_"
    looks[ #looks + 1 ] = { ring = true, effect = own( kind .. aura ), every = 99, under = 1, scale = circle / 10 }
  end
  if ability_Beryl_Q_Pillar.glow then
    looks[ #looks + 1 ] = { effect = own( modifier_Beryl_Q_Pillar.glows[ aura ] ), every = 2, under = 2, scale = 4.67 }
  end
  return looks
end
nAbility.RegisterAbility( "modifier_Beryl_Q_Pillar" )

-- every standing pillar of the match, oldest first: { caster, team, pos, aura, over }. The passive reads it for the auras
beryl_pillars = beryl_pillars or {}

local function ground( effect, p, scale )
  local e = nEffect.CreateEffect( true, effect, kObjIDNone, p.pillarPosition, kZeroVector, p.myObjectID, p.myTeam, 0,
    kObjIDNone, kZeroVector, 0 )
  if e ~= nil and scale ~= nil then nGameObject.SetScale( e, scale ) end
  return e
end
local function wipe( e ) if e ~= nil then nEffect.DestroyEffect( kObjIDNone, false, e ) end end

-- tells her own game where pillars stand, for the spacing while aiming
local function tellAim( p, what )
  local aim = nModifier.GetFirstModifierByGUID( p.myObjectID, modifier_Beryl_Q_Pillar.aimMod )
  if aim ~= nil and aim ~= kObjIDNone then
    nAbility.SendMessageToClientAbility( aim, { eventID = what, forcefieldObject = p.aimKey, forcefieldLocation = p.pillarPosition } )
  end
end

-- over the limit = the oldest goes
local function crumble( p, most )
  local mine = 0
  for i = #beryl_pillars, 1, -1 do
    local other = beryl_pillars[ i ]
    if other.caster == p.myObjectID and not other.over then
      mine = mine + 1
      if mine > most then other.over = true end
    end
  end
end

-- the crystal comes down while the ring warns everyone; its spot counts for the aiming from now on. It hangs on a drop
-- projectile, like the shell of Desecrator's ultimate: every player's game flies that itself, so the fall is seen.
-- (Moving it with SetPosition isn't sent to the players as a movement.)
local function fall( p )
  local q, m = ability_Beryl_Q_Pillar, modifier_Beryl_Q_Pillar
  local to, fallTime = p.pillarPosition, p.air or q.fallTime  -- air: seconds, from her R
  p.spot = { caster = p.myObjectID, pos = to }
  beryl_spots[ #beryl_spots + 1 ] = p.spot  -- keeps the next one away
  p.warning = ground( sized( "beryl_warning", p.air ~= nil and ability_Beryl_R_Slam.blast or q.blastRadius ), p )  -- the ring of Desecrator's E
  p.fallingID = nObjectManager.CreateObject( p.look.noun, p.myTeam, nVector.create( to.x, to.y, to.z + q.fallHeight ), p.turn,
    q.crystalRadius / m.crystalOwnRadius )
  p.aimKey = p.fallingID
  tellAim( p, "forcefield_add" )
  p.drop = nProjectile.SpawnDropProjectile( m, p, p.snapshot, m.dropNoun, p.myObjectID, to, q.fallHeight, 0, 0,
    kNullAsset, kNullAsset, kNullAsset, q.fallHeight / fallTime, 0, 0, 0, 0, 0, nil, p.rank, kNullAsset, 1, 0 )
  p.dropID = nProjectile.GetProjectileObject( p.drop )
  if p.dropID ~= nil and p.dropID ~= kObjIDNone then
    nLocomotion.AttachObject( p.fallingID, p.dropID, kZeroVector, false, false, 0, false )
  end
  nThread.WaitForXSeconds( fallTime, kObjIDNone )
  modifier_Beryl_Q_Pillar.Landed( p )
end

local function land( p )
  local q, m = ability_Beryl_Q_Pillar, modifier_Beryl_Q_Pillar
  -- everybody inside the wall is moved to the nearest free spot (Sakari's way)
  local all = nBit.Or( nTargetType.EnemyPlayers, nTargetType.EnemyNPCs, nTargetType.AllyPlayers, nTargetType.AllyNPCs, nTargetType.Self )
  for _, who in ipairs( nObjectManager.GetObjectsInRadius( p.pillarPosition, q.pushRadius, nGetObjectsSortType.FurthestDistance,
      all, p.myTeam, kObjIDNone, p.myObjectID, 0, 0 ) ) do
    local at = nGameObject.GetPosition( who )
    local dx, dy = at.x - p.pillarPosition.x, at.y - p.pillarPosition.y
    local inside = dx * dx + dy * dy < q.pushRadius * q.pushRadius  -- the search also finds whoever only touches the wall
    local found, free = nLocomotion.GetClosestPosition( who, at )
    if inside and found and free ~= nil then
      local far = nVector.distance( at, free )
      nLocomotion.JumpToPoint( who, free, far * 0.075, nGameObject.GetFacing( who ), 0, 0.5, far / 2, false, true, 0, nJumpPriority.Low )
    end
  end
  if p.air ~= nil then return end  -- her R deals its own damage
  local foes, first = nBit.Or( nTargetType.EnemyPlayers, nTargetType.EnemyNPCs ), true
  for _, who in ipairs( nObjectManager.GetObjectsInRadius( p.pillarPosition, q.blastRadius,
      nGetObjectsSortType.Distance, foes, p.myTeam, kObjIDNone, p.myObjectID, q.descriptors, 0 ) ) do if q.Inside( p.pillarPosition, who, q.blastRadius ) then
    if q.hitFlash then
      nEffect.CreateEffect( false, first and m.hitEffect or own( "beryl_rocks_100" ), who, kZeroVector, kZeroVector, p.myObjectID, p.myTeam, 0, kObjIDNone, kZeroVector, 0 )
    end
    first = false
    local times = q.IsMonster( who ) and q.monsterTimes or 1
    nGameObject.TakeDamage( p.snapshot, who, nAbility.GetRankedValue( q.damage, p.rank ) * times, q.damageCoefficient * times, q.descriptors, kZeroVector )
  end end
end

P[ nAbilityFns.Activate ] = function( p )
  nModifier.SetDuration( kObjIDNone, ( p.air or ability_Beryl_Q_Pillar.fallTime ) + ability_Beryl_Q_Pillar.lifespan[ #ability_Beryl_Q_Pillar.lifespan ] + modifier_Beryl_Q_Pillar.breakSeconds + 1 )
end

P[ nAbilityFns.Tick ] = function( p )
  local q, m = ability_Beryl_Q_Pillar, modifier_Beryl_Q_Pillar
  local face = math.rad( q.face )  -- always the same side to the camera: the gear, the tube and the fork, and the jets fit the boosters
  p.turn = nMathUtil.GetQuaternionFromFacingAndPosition( nVector.create( -math.sin( face ), math.cos( face ), 0 ), nGameObject.GetPosition( p.myObjectID ) )
  p.stance = p.stance or 1
  local aura = ability_Beryl_W_Aura.order[ p.stance ]
  p.look = m.crystals[ aura ]
  fall( p )
  p.wallID = nObjectManager.CreateObject( m.wall, p.myTeam, p.pillarPosition, p.turn, q.wallRadius / m.wallOwnRadius )
  p.crystalID = nObjectManager.CreateObject( p.look.noun, p.myTeam, p.pillarPosition, p.turn, q.crystalRadius / m.crystalOwnRadius )
  nEffect.CreateEffect( false, m.landEffect, kObjIDNone, p.pillarPosition, kZeroVector, p.myObjectID, p.myTeam, 0, kObjIDNone, kZeroVector, 0 )
  if p.air == nil then nEffect.CreateEffect( false, own( q.landSound == 4 and "sculptor_basic_impact_effect" or "beryl_thud_" .. q.landSound ), kObjIDNone, p.pillarPosition, kZeroVector, p.myObjectID, p.myTeam, 0, kObjIDNone, kZeroVector, 0 ) end
  nEffect.CreateEffect( false, percent( "beryl_slam", p.air ~= nil and ability_Beryl_R_Slam.slamSize or q.slamSize ), kObjIDNone, p.pillarPosition, kZeroVector, p.myObjectID, p.myTeam, 0, kObjIDNone, kZeroVector, 0 )
  for i = 1, q.rockBursts do
    local turn, at = 2 * math.pi * i / q.rockBursts, p.pillarPosition
    nEffect.CreateEffect( false, percent( "beryl_rocks", q.rockSize ), kObjIDNone, nVector.create( at.x + q.rockBurstRadius * math.cos( turn ), at.y + q.rockBurstRadius * math.sin( turn ), at.z ),
      kZeroVector, p.myObjectID, p.myTeam, 0, kObjIDNone, kZeroVector, 0 )
  end
  p.cracks = ground( own( "beryl_cracks" ), p )
  p.jets = ground( own( "beryl_jets" ), p )
  nEffect.CreateEffect( false, own( "beryl_landing" ), kObjIDNone, p.pillarPosition, kZeroVector, p.myObjectID, p.myTeam, 0, kObjIDNone, kZeroVector, 0 )
  local circle, stronger, blast = m.Circle( p.myObjectID )
  if p.key == nil then  -- a number of its own; her R hands the old one on, so a moved pillar counts once for the passive
    beryl_keys = ( beryl_keys or 0 ) + 1
    p.key = beryl_keys
  end
  p.entry = { key = p.key, caster = p.myObjectID, team = p.myTeam, pos = p.pillarPosition, aura = aura, stance = p.stance, snapshot = p.snapshot, circle = circle, blast = blast,
    strength = stronger or 1 }  -- a bigger ring is a stronger aura, also for pillars dropped during R (DECIDED)
  p.looks = m.Looks( aura, circle, blast )
  beryl_pillars[ #beryl_pillars + 1 ] = p.entry
  crumble( p, nAbility.GetRankedValue( q.standing, p.rank ) )
  land( p )

  p.shown = {}  -- per look: { now, old, next = when to play it again, drop = when the old one goes }
  p.ends = nGameSimulator.GetGameTime() + nAbility.GetRankedValue( q.lifespan, p.rank )
  while nGameSimulator.GetGameTime() < p.ends and not p.entry.over do
    local t = nGameSimulator.GetGameTime()
    local left = p.ends - t
    local now, much, inner = m.Circle( p.myObjectID )
    p.entry.strength = much or 1
    if now ~= p.entry.circle then  -- her R began or ended: another ring
      p.entry.circle, p.entry.blast = now, inner
      p.looks = m.Looks( aura, now, inner )
      for i, look in ipairs( p.looks ) do
        local s = p.shown[ i ]
        if look.ring and s ~= nil then wipe( s.now ) wipe( s.old ) s.now, s.old, s.next = nil, nil, t end
      end
    end
    if left <= q.warnTime then
      -- about to go: it gears up to take off, the flame shrinks away. The rings stay
      if not p.gearing then
        p.gearing = true
        nGameObject.SetAnimationState( p.crystalID, p.look.shake )
        wipe( p.jets )
        p.jets = ground( own( "beryl_jets_hot" ), p )
      end
      for i, look in ipairs( p.looks ) do
        local s = p.shown[ i ]
        if s ~= nil and not look.ring then
          if t >= ( p.flameAt or 0 ) then
            p.flameAt = t + q.flameStep
            wipe( s.old )
            s.old = s.now
            s.now = ground( look.effect, p, look.scale * ( q.flameEnd + ( 1 - q.flameEnd ) * left / q.warnTime ) )
          end
        end
      end
    end
    for i, look in ipairs( p.looks ) do if look.ring or left > q.warnTime then
      local s = p.shown[ i ] or { next = t }
      p.shown[ i ] = s
      if s.old ~= nil and t >= s.drop then wipe( s.old ) s.old = nil end
      if t >= s.next then
        wipe( s.old )
        s.old, s.drop = s.now, t + look.under
        s.now, s.next = ground( look.effect, p, look.scale ), t + look.every
      end
    end end
    nThread.WaitForXSeconds( left <= q.warnTime and 0.03 or 0.1, kObjIDNone )
  end

  -- time ran out, over the limit or called by her R: it flies away. Only E blows it up where it stands
  if not p.entry.blown then
    p.leaving, p.crystalID = p.crystalID, nil
    nGameObject.SetAnimationState( p.leaving, p.look.launch )
    nEffect.CreateEffect( false, own( "beryl_liftoff" ), kObjIDNone, p.pillarPosition, kZeroVector, p.myObjectID, p.myTeam, 0, kObjIDNone, kZeroVector, 0 )
  end
  modifier_Beryl_Q_Pillar.Clear( p )
  nThread.WaitForXSeconds( q.launchTime, kObjIDNone )
  modifier_Beryl_Q_Pillar.Gone( p )
  nThread.WaitForXSeconds( m.breakSeconds, kObjIDNone )
  wipe( p.boom )
  p.boom = nil
end

-- takes the ring and the falling crystal away; safe to call twice
P.Landed = function( p )
  wipe( p.warning )
  p.warning = nil
  if p.fallingID ~= nil then nObjectManager.RemoveObjectById( p.fallingID ) p.fallingID = nil end
end

-- takes the crystal that flew away; safe to call twice
P.Gone = function( p )
  if p.leaving ~= nil then nObjectManager.RemoveObjectById( p.leaving ) p.leaving = nil end
end

-- takes the pillar away; safe to call twice
P.Clear = function( p )
  modifier_Beryl_Q_Pillar.Landed( p )
  for i = #beryl_pillars, 1, -1 do
    if beryl_pillars[ i ] == p.entry then table.remove( beryl_pillars, i ) end
  end
  for i = #beryl_spots, 1, -1 do
    if beryl_spots[ i ] == p.spot then table.remove( beryl_spots, i ) end
  end
  for _, s in pairs( p.shown or {} ) do wipe( s.now ) wipe( s.old ) end
  p.shown = {}
  wipe( p.cracks ) wipe( p.jets )
  p.cracks, p.jets = nil, nil
  if p.aimKey ~= nil then tellAim( p, "forcefield_remove" ) p.aimKey = nil end
  if p.wallID ~= nil then
    nObjectManager.RemoveObjectById( p.wallID )
    p.wallID = nil
  end
  if p.crystalID ~= nil then nObjectManager.RemoveObjectById( p.crystalID ) p.crystalID = nil end
end

P[ nAbilityFns.Deactivate ] = function( p )
  modifier_Beryl_Q_Pillar.Clear( p )
  modifier_Beryl_Q_Pillar.Gone( p )
  wipe( p.boom )
end
