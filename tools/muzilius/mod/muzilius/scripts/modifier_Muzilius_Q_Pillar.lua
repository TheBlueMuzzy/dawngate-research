-- One standing pillar: wall + crystal, the landing hit, its circle and looks, and the blast when it goes.
-- Lives on Muzilius (one per pillar) and outlasts his death. Numbers: ability_Muzilius_Q_Pillar.
require( "Abilities!ability_Muzilius_Q_Pillar.lua" )
modifier_Muzilius_Q_Pillar = nAbility.create()
local P = modifier_Muzilius_Q_Pillar
P.deactivationType = nDeactivationType.OnAgentDestroyed
P.wall = nUtil.GetAsset( "Ability_SnowQueen_Forcefield.Noun" )
P.wallOwnRadius = 3.8      -- Sakari's wall at size 1
P.crystal = nUtil.GetAsset( "snowQueen_crystala.Noun" )
P.crystalOwnRadius = 0.85  -- the crystal model at size 1
P.aimMod = nUtil.SPID( "modifier_Muzilius_Q_Aim" )
P.landEffect = nUtil.GetAsset( "SnowQueen_passive_crystal_respawn_effect.ServerEventDef" )
P.breakEffect = nUtil.GetAsset( "loremaster_E_AOE_blast_effect.ServerEventDef" )
P.breakWide = 3.5
P.breakSeconds = 2
-- on the ground, silent copies (mod.json, silentEffects). wide = the radius the picture was made for; every = seconds
-- between replays (they are short); under = seconds the last one stays below the new one
P.looks = {
  { effect = nUtil.GetAsset( "muzilius_circle.ServerEventDef" ), wide = 7, every = 7.5, under = 0.5 },
  { effect = nUtil.GetAsset( "muzilius_speed.ServerEventDef" ), wide = 3.53, every = 1, under = 1 },
  { effect = nUtil.GetAsset( "muzilius_slow.ServerEventDef" ), wide = 10.53, every = 1.75, under = 1.75 },
}
nAbility.RegisterAbility( "modifier_Muzilius_Q_Pillar" )

-- every standing pillar of the match, oldest first: { caster, team, pos, over }. The passive reads it for the auras
muzilius_pillars = muzilius_pillars or {}

local function ground( effect, p, wide, radius )
  local e = nEffect.CreateEffect( true, effect, kObjIDNone, p.pillarPosition, kZeroVector, p.myObjectID, p.myTeam, 0,
    kObjIDNone, kZeroVector, 0 )
  if e ~= nil then nGameObject.SetScale( e, radius / wide ) end
  return e
end
local function wipe( e ) if e ~= nil then nEffect.DestroyEffect( kObjIDNone, false, e ) end end

-- tells his own game where pillars stand, for the spacing while aiming
local function tellAim( p, what )
  local aim = nModifier.GetFirstModifierByGUID( p.myObjectID, modifier_Muzilius_Q_Pillar.aimMod )
  if aim ~= nil and aim ~= kObjIDNone then
    nAbility.SendMessageToClientAbility( aim, { eventID = what, forcefieldObject = p.wallID, forcefieldLocation = p.pillarPosition } )
  end
end

-- over the limit = the oldest goes
local function crumble( p, most )
  local mine = 0
  for i = #muzilius_pillars, 1, -1 do
    local other = muzilius_pillars[ i ]
    if other.caster == p.myObjectID and not other.over then
      mine = mine + 1
      if mine > most then other.over = true end
    end
  end
end

local function land( p )
  local q, m = ability_Muzilius_Q_Pillar, modifier_Muzilius_Q_Pillar
  -- everybody inside the wall is moved to the nearest free spot (Sakari's way)
  local all = nBit.Or( nTargetType.EnemyPlayers, nTargetType.EnemyNPCs, nTargetType.AllyPlayers, nTargetType.AllyNPCs, nTargetType.Self )
  for _, who in ipairs( nObjectManager.GetObjectsInRadius( p.pillarPosition, q.pushRadius, nGetObjectsSortType.FurthestDistance,
      all, p.myTeam, kObjIDNone, p.myObjectID, 0, 0 ) ) do
    local at = nGameObject.GetPosition( who )
    local found, free = nLocomotion.GetClosestPosition( who, at )
    if found and free ~= nil then
      local far = nVector.distance( at, free )
      nLocomotion.JumpToPoint( who, free, far * 0.075, nGameObject.GetFacing( who ), 0, 0.5, far / 2, false, true, 0, nJumpPriority.Low )
    end
  end
  local foes = nBit.Or( nTargetType.EnemyPlayers, nTargetType.EnemyNPCs )
  for _, who in ipairs( nObjectManager.GetObjectsInRadius( p.pillarPosition, nAbility.GetRankedValue( q.radius, p.rank ),
      nGetObjectsSortType.Distance, foes, p.myTeam, kObjIDNone, p.myObjectID, q.descriptors, 0 ) ) do
    nGameObject.TakeDamage( p.snapshot, who, nAbility.GetRankedValue( q.damage, p.rank ), q.damageCoefficient, q.descriptors, kZeroVector )
  end
end

P[ nAbilityFns.Activate ] = function( p )
  nModifier.SetDuration( kObjIDNone, ability_Muzilius_Q_Pillar.lifespan + modifier_Muzilius_Q_Pillar.breakSeconds + 1 )
end

P[ nAbilityFns.Tick ] = function( p )
  local q, m = ability_Muzilius_Q_Pillar, modifier_Muzilius_Q_Pillar
  p.turn = nMathUtil.GetQuaternionFromFacingAndPosition( nGameObject.GetFacing( p.myObjectID ), nGameObject.GetPosition( p.myObjectID ) )
  p.wallID = nObjectManager.CreateObject( m.wall, p.myTeam, p.pillarPosition, p.turn, q.wallRadius / m.wallOwnRadius )
  p.crystalID = nObjectManager.CreateObject( m.crystal, p.myTeam, p.pillarPosition, p.turn, q.crystalRadius / m.crystalOwnRadius )
  nEffect.CreateEffect( false, m.landEffect, kObjIDNone, p.pillarPosition, kZeroVector, p.myObjectID, p.myTeam, 0, kObjIDNone, kZeroVector, 0 )
  p.entry = { caster = p.myObjectID, team = p.myTeam, pos = p.pillarPosition }
  muzilius_pillars[ #muzilius_pillars + 1 ] = p.entry
  crumble( p, nAbility.GetRankedValue( q.standing, p.rank ) )
  tellAim( p, "forcefield_add" )
  land( p )

  p.shown = {}  -- per look: { now, old, next = when to play it again, drop = when the old one goes }
  p.ends = nGameSimulator.GetGameTime() + q.lifespan
  while nGameSimulator.GetGameTime() < p.ends and not p.entry.over do
    local t = nGameSimulator.GetGameTime()
    for i, look in ipairs( m.looks ) do
      local s = p.shown[ i ] or { next = t }
      p.shown[ i ] = s
      if s.old ~= nil and t >= s.drop then wipe( s.old ) s.old = nil end
      if t >= s.next then
        wipe( s.old )
        s.old, s.drop = s.now, t + look.under
        s.now, s.next = ground( look.effect, p, look.wide, q.auraRadius ), t + look.every
      end
    end
    nThread.WaitForXSeconds( 0.25, kObjIDNone )
  end

  p.boom = ground( m.breakEffect, p, m.breakWide, q.auraRadius )
  modifier_Muzilius_Q_Pillar.Clear( p )
  nThread.WaitForXSeconds( m.breakSeconds, kObjIDNone )
  wipe( p.boom )
  p.boom = nil
end

-- takes the pillar away; safe to call twice
P.Clear = function( p )
  for i = #muzilius_pillars, 1, -1 do
    if muzilius_pillars[ i ] == p.entry then table.remove( muzilius_pillars, i ) end
  end
  for _, s in pairs( p.shown or {} ) do wipe( s.now ) wipe( s.old ) end
  p.shown = {}
  if p.wallID ~= nil then
    tellAim( p, "forcefield_remove" )
    nObjectManager.RemoveObjectById( p.wallID )
    p.wallID = nil
  end
  if p.crystalID ~= nil then nObjectManager.RemoveObjectById( p.crystalID ) p.crystalID = nil end
end

P[ nAbilityFns.Deactivate ] = function( p )
  modifier_Muzilius_Q_Pillar.Clear( p )
  wipe( p.boom )
end
