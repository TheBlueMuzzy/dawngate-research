-- Branson's passive, Vanguard's Resolve: all bonus Armor and Magic Resistance on the held shield, charge from blocking its damage type.
-- It is also his engine room: it runs the thrown shield, Bulwark and the spin, 20 times a second. One table per Branson: branson[ id ].
--   held 1 = Sentinel (physical, orange), 2 = Sanctum (magical, purple) - charge 0-100
--   shield = the thrown one { phase = out / planted / back } - bulwark, spin = while they last - w, r = is the key down
require( "Abilities!ability_Branson_Q_Slam.lua" )
require( "Abilities!ability_Branson_Q_Back.lua" )
require( "Abilities!ability_Branson_E_Pull.lua" )
require( "Abilities!ability_Branson_W_Shields.lua" )
require( "Abilities!ability_Branson_R_Spin.lua" )
require( "Modifiers!modifier_Branson_Taunt.lua" )
require( "Modifiers!modifier_Branson_Hook.lua" )
require( "Modifiers!modifier_Branson_Screen.lua" )
modifier_Branson_Passive = nAbility.create()
local M = modifier_Branson_Passive

-- ===== values to play with =====
M.most = 100
M.healthPerCharge = 0.015    -- damage of the held type worth this part of his max Health (before resistances) = 1 charge
M.fromOthers = 0.4           -- minions and monsters count this much; shapers and towers fully
M.haste = 0.3                -- Haste per charge
M.deathKeeps = 0.5
-- ===============================
M.duration = { 0 }
M.icon = "Heroes/Sculptor/shared/ui/textures/sculptor_p_active_full.dds"
M.localizedGroup = nUtil.SPID( "branson" )
M.localizedName = nUtil.ToGUID( "0x4d5b000d" )
M.localizedDescription = nUtil.ToGUID( "0x4d5b000e" )
M.localizedShortDescription = nUtil.ToGUID( "0x4d5b000f" )
M.deactivationType = nDeactivationType.OnAgentDestroyed
M.activationType = nActivationType.Unique
M.descriptors = nDescriptors.IsPassive
M.every = 0.05
M.lift = 1.3                 -- a thrown shield stands on its rim: its middle is this far up
M.me = nUtil.SPID( "modifier_Branson_Passive" )
M.screen = nUtil.SPID( "modifier_Branson_Screen" )
M.hookMod = nUtil.SPID( "modifier_Branson_Hook" )
M.tauntMod = nUtil.SPID( "modifier_Branson_Taunt" )
M.types = { nDescriptors.IsPhysicalDamage, nDescriptors.IsMagicalDamage }
M.resists = { "PhysicalDamageReduction", "MagicalDamageReduction" }
M.shreds = { "ArmorReductionPercentDecrease", "MagicResistReductionPercentDecrease" }
M.nouns = { nUtil.GetAsset( "branson_sentinel.Noun" ), nUtil.GetAsset( "branson_sanctum.Noun" ) }
M.lit = { nUtil.SPID( "branson_sentinel_lit" ), nUtil.SPID( "branson_sanctum_lit" ) }   -- the materials of the shields on his arms
M.dim = { nUtil.SPID( "branson_sentinel_dim" ), nUtil.SPID( "branson_sanctum_dim" ) }
-- Raina's moves (mod.json moves), one set per held shield: that side stands forward, the other arm slams
M.stands = { nUtil.SPID( "branson_stand_sentinel" ), nUtil.SPID( "branson_stand_sanctum" ) }
M.runs = { nUtil.SPID( "branson_run_sentinel" ), nUtil.SPID( "branson_run_sanctum" ) }
M.stops = { nUtil.SPID( "branson_stop_sentinel" ), nUtil.SPID( "branson_stop_sanctum" ) }
M.slams = { nUtil.SPID( "branson_slam_sentinel" ), nUtil.SPID( "branson_slam_sanctum" ) }
M.pulls = { nUtil.SPID( "branson_pull_sentinel" ), nUtil.SPID( "branson_pull_sanctum" ) }   -- Kahgen's heave: over his legs' own move
M.orbits = { nUtil.GetAsset( "branson_orbit_sentinel.Noun" ), nUtil.GetAsset( "branson_orbit_sanctum.Noun" ) }  -- they turn by themselves
M.carrier = nUtil.GetAsset( "Ability_Fireball.Noun" )   -- the unseen thing a flying shield hangs on
local function fx( name ) return nUtil.GetAsset( name .. ".ServerEventDef" ) end
M.chainFx = fx( "branson_chain" )
M.colours = { "sentinel", "sanctum" }
M.foes = nBit.Or( nTargetType.EnemyPlayers, nTargetType.EnemyNPCs )
nAbility.RegisterAbility( "modifier_Branson_Passive" )

M[ nAbilityFns.TranslateToken ] = function( p )
  local m, s = modifier_Branson_Passive, branson and branson[ tostring( p.myObjectID ) ]
  p.translatedToken = 0
  if p.token == "haste" then p.translatedToken = m.haste * m.most
  elseif p.token == "charge" then p.translatedToken = s and s.charge or nGameObject.GetResourcePoints( p.myObjectID ) end
  return p.translatedToken
end

branson = branson or {}
M.State = function( id )
  local s = branson[ tostring( id ) ]
  if s == nil then
    s = { id = id, team = nGameObject.GetTeam( id ), held = 1, charge = 0, stats = {}, immune = {}, shredded = {}, w = {}, r = {}, alive = true }
    branson[ tostring( id ) ] = s
  end
  return s
end

-- ---- small helpers ----
local function now() return nGameSimulator.GetGameTime() end
local function alive( id ) return id ~= nil and id ~= kObjIDNone and nObjectManager.IsValidObject( id ) and nGameObject.IsAlive( id ) end
local function flat( a, b ) local dx, dy = a.x - b.x, a.y - b.y return math.sqrt( dx * dx + dy * dy ) end
local function has( id, kind )
  local list = nModifier.GetModifiersMatchingDebuffDescriptor( id, nDebuffDescriptors[ kind ] )
  return list ~= nil and nUtil.GetGUIDArrayCount( list ) > 0
end
M.Stunned = function( id ) return has( id, "IsStun" ) or has( id, "IsSuppression" ) end
M.Rooted = function( id ) return has( id, "IsRoot" ) or has( id, "IsPin" ) end
local function rank( s, ability ) return math.max( 1, nAbility.GetAbilityRank( s.id, ability ) or 1 ) end
local function show( s, name, spot, on )
  return nEffect.CreateEffect( false, fx( name ), on or kObjIDNone, on and kZeroVector or spot, kZeroVector, s.id, s.team, 0, kObjIDNone, kZeroVector, 0 )
end
local function keepShowing( s, name, on )
  return nEffect.CreateEffect( true, fx( name ), on, kZeroVector, kZeroVector, s.id, s.team, 0, kObjIDNone, kZeroVector, 0 )
end
local function setStat( s, slot, stat, amount )
  local had = s.stats[ slot ]
  if had ~= nil and math.abs( had.amount - amount ) < 0.01 then return end
  if had ~= nil then nAttribute.RemoveAttributeModifier( s.id, had.token ) s.stats[ slot ] = nil end
  if math.abs( amount ) >= 0.01 then
    s.stats[ slot ] = { amount = amount, token = nAttribute.AddAttributeModifier( s.id, nAttributeType[ stat ], amount, nAttributeOp.kAdd ) }
  end
end
local function near( s, spot, radius, kinds )
  local list = {}
  for _, who in ipairs( nObjectManager.GetObjectsInRadius( spot, radius, nGetObjectsSortType.Distance, kinds or M.foes, s.team, kObjIDNone, s.id, 0, 0 ) ) do
    if alive( who ) and flat( nGameObject.GetPosition( who ), spot ) <= radius + 0.75 then list[ #list + 1 ] = who end  -- + about half a body
  end
  return list
end
-- damage with his numbers of this moment, for the kill credit and the death recap in the ability's name
M.Hit = function( s, who, ability, amount, coefficient, kind )
  local shot = nAttribute.CreateAttributeSnapshot_FromObject( s.id, ability )
  nAttribute.SetSnapshotSpawningAbilityGUID( shot, ability )
  nGameObject.TakeDamage( shot, who, amount, coefficient, nBit.Or( nDescriptors.IsAoE, M.types[ kind ] ), kZeroVector )
  nAttribute.RemoveAttributeSnapshot( shot )
end
local function stronger( s, much ) return 1 + much * s.charge / modifier_Branson_Passive.most end

-- ---- hooks: brings an enemy to just in front of him ----
M.CanMove = function( who )
  if nGameObject.IsStructure( who ) then return false end
  local kind = nGameObject.GetNPCType( who )
  if kind == nNPCType.ObjectiveMajor or kind == nNPCType.ObjectiveMedium or kind == nNPCType.Guardian or kind == nNPCType.Tower
    or kind == nNPCType.Locus or kind == nNPCType.Nub or kind == nNPCType.GoldMine or kind == nNPCType.Ward then return false end
  return ( nAttribute.GetAttributeValue( who, nAttributeType.ImmuneToKnockback ) or 0 ) <= 0
end
M.Hook = function( s, who, speed )
  local m, q = modifier_Branson_Passive, ability_Branson_Q_Slam
  if not alive( who ) or not m.CanMove( who ) then return false end
  if flat( nGameObject.GetPosition( s.id ), nGameObject.GetPosition( who ) ) <= q.dropAt + 0.2 then return true end       -- already with him
  local params = nTable.CreateTable()
  nTable.SetTableValue( params, "speed", speed )
  nModifier.RequestModifier( who, s.id, m.hookMod, s.p.snapshot, 1, kZeroVector, params )
  show( s, "branson_hooked", nil, who )
  return true
end

-- ---- the thrown shield ----
local function wipeShield( s )
  local x = s.shield
  if x == nil then return end
  if x.chain ~= nil and x.object ~= nil then nEffect.DestroyEffect( x.object, false, x.chain ) x.chain = nil end
  if x.object ~= nil then nObjectManager.RemoveObjectById( x.object ) x.object = nil end
  s.shield = nil
end
M.WipeShield = wipeShield
-- a shield in the air: every player's game flies the carrier itself, the shield hangs on it
local function fly( s, x, from, to, speed )
  local m = modifier_Branson_Passive
  from, to = nVector.create( from.x, from.y, from.z + m.lift ), nVector.create( to.x, to.y, to.z + m.lift )
  local far = math.max( 0.1, flat( from, to ) )
  local way = nVector.create( ( to.x - from.x ) / far, ( to.y - from.y ) / far, 0 )
  local turn = nMathUtil.GetQuaternionFromFacingAndPosition( way, from )
  if x.object == nil then x.object = nObjectManager.CreateObject( m.nouns[ x.kind ], s.team, from, turn, 1 ) end
  local shot = nProjectile.SpawnProjectile( m, s.p, s.p.snapshot, m.carrier, s.id, from, way, far, 0, kNullAsset, kNullAsset, kNullAsset, speed,
    0, 0, 0, 0, 0, 0, 0, nil, 1, 1, nProjectileFlags.NoForwardOffset )
  local carrier = shot and nProjectile.GetProjectileObject( shot )
  if carrier ~= nil and carrier ~= kObjIDNone then nLocomotion.AttachObject( x.object, carrier, kZeroVector, false, false, 0, false ) end
  if x.chain == nil then
    x.chain = nEffect.CreateEffect( true, m.chainFx, x.object, kZeroVector, kZeroVector, s.id, s.team, 0, s.id, kZeroVector, 0 )
  end
  return far / speed
end
-- who stands on the line from a to b between the two shares of it, within width
local function onLine( s, a, b, low, high, width )
  local list, dx, dy = {}, b.x - a.x, b.y - a.y
  local long = math.max( 0.01, dx * dx + dy * dy )
  local middle = nVector.create( ( a.x + b.x ) / 2, ( a.y + b.y ) / 2, a.z )
  for _, who in ipairs( near( s, middle, math.sqrt( long ) / 2 + width ) ) do
    local at = nGameObject.GetPosition( who )
    local share = ( ( at.x - a.x ) * dx + ( at.y - a.y ) * dy ) / long
    local px, py = a.x + dx * share - at.x, a.y + dy * share - at.y
    if share >= low - 0.03 and share <= high + 0.03 and px * px + py * py <= ( width + 0.5 ) ^ 2 then list[ #list + 1 ] = who end
  end
  return list
end
-- who touches the hook's box: it starts at spot (the shield) and points to him
local function inHook( s, spot, home )
  local q, list = ability_Branson_Q_Slam, {}
  local dx, dy = home.x - spot.x, home.y - spot.y
  local far = math.sqrt( dx * dx + dy * dy )
  for _, who in ipairs( near( s, spot, q.hookLong + q.hookWide ) ) do
    local at, body = nGameObject.GetPosition( who ), 0.75
    local ax, ay = at.x - spot.x, at.y - spot.y
    local along, side = ( ax * dx + ay * dy ) / math.max( 0.01, far ), math.abs( ax * dy - ay * dx ) / math.max( 0.01, far )
    if far < 1 or ( along >= -q.hookBack - body and along <= q.hookLong + body and side <= q.hookWide + body ) then list[ #list + 1 ] = who end
  end
  return list
end
M.Throw = function( s, way, far, qRank )
  local from = nGameObject.GetPosition( s.id )
  local to = nVector.create( from.x + way.x * far, from.y + way.y * far, from.z )
  local found, free = nLocomotion.GetClosestPosition( s.id, to )
  if found and free ~= nil then to = free end
  local x = { phase = "out", kind = 3 - s.held, from = from, pos = to, rank = qRank, start = now(), type = s.held, times = stronger( s, ability_Branson_Q_Slam.fullCharge ) }
  s.shield = x
  x.long = fly( s, x, from, to, ability_Branson_Q_Slam.speed )
end
-- hook = false: it only comes home (his death, R)
M.Recall = function( s, hook )
  local q, x = ability_Branson_Q_Slam, s.shield
  if x == nil or x.phase == "back" then return end
  if not hook then
    wipeShield( s )
  else
    x.phase, x.start, x.from, x.to, x.hooked = "back", now(), x.pos, nGameObject.GetPosition( s.id ), {}
    for _, who in ipairs( inHook( s, x.pos, x.to ) ) do     -- those next to it on his side go first
      x.hooked[ tostring( who ) ] = true
      modifier_Branson_Passive.Hook( s, who, q.returnSpeed )
    end
    x.long = fly( s, x, x.from, x.to, q.returnSpeed )
    if alive( s.id ) then nGameObject.SetOverlayAnimationState( s.id, modifier_Branson_Passive.pulls[ s.held ] ) end
  end
  local wait = nAbility.GetRankedValue( q.cooldown, rank( s, q.me ) ) / ( 1 + q.hasteCoefficient * nAttribute.GetAttributeValue( s.id, nAttributeType.Haste ) / 100 )
  nAbility.SetCooldownRemaining( s.id, wait, q.me )
end
-- he pressed for it: now, or as soon as it can (runShield looks 20 times a second), so a press is never lost
M.PullBack = function( s )
  if s.shield ~= nil and s.shield.phase == "planted" then s.shield.wanted = true end
end
local function runShield( s, t )
  local q, m, x = ability_Branson_Q_Slam, modifier_Branson_Passive, s.shield
  if x == nil then return end
  if x.phase == "out" then
    if t - x.start >= x.long then
      x.phase, x.at = "planted", t
      nLocomotion.DetachObject( x.object )
      nGameObject.SetPosition( x.object, nVector.create( x.pos.x, x.pos.y, x.pos.z + m.lift ) )
      show( s, "branson_plant", x.pos )
      for _, who in ipairs( near( s, x.pos, q.radius[ 1 ] ) ) do
        show( s, "branson_hit_" .. m.colours[ x.type ], nil, who )
        m.Hit( s, who, q.me, nAbility.GetRankedValue( q.damage, x.rank ) * x.times, q.damageCoefficient * x.times, x.type )
      end
    end
  elseif x.phase == "planted" then
    if x.wanted and t - x.at >= q.recastAfter and s.bulwark == nil and not s.pulling then
      m.Recall( s, true )
    elseif t - x.at >= q.planted or ( flat( nGameObject.GetPosition( s.id ), x.pos ) > q.chain and not s.pulling ) then
      if not s.pulling then m.Recall( s, true ) end
    end
  else
    local share = math.min( 1, ( t - x.start ) / math.max( 0.01, x.long ) )
    for _, who in ipairs( onLine( s, x.from, x.to, 0, share, q.hookWide ) ) do
      if not x.hooked[ tostring( who ) ] then
        x.hooked[ tostring( who ) ] = true
        m.Hook( s, who, q.returnSpeed )
      end
    end
    if share >= 1 then wipeShield( s ) end
  end
end
M.Smash = function( s, spot, eRank )
  local e, m = ability_Branson_E_Pull, modifier_Branson_Passive
  local times = stronger( s, e.fullCharge )
  show( s, "branson_smash", spot )
  for _, who in ipairs( near( s, spot, e.radius[ 1 ] ) ) do
    show( s, "branson_hit_" .. m.colours[ s.held ], nil, who )
    m.Hit( s, who, e.me, nAbility.GetRankedValue( e.damage, eRank ) * times, e.damageCoefficient * times, s.held )
  end
end

-- ---- W: tap = swap, hold = Bulwark ----
local function endBulwark( s )
  if s.bulwark == nil then return end
  if s.bulwark.look ~= nil then nEffect.DestroyEffect( s.id, false, s.bulwark.look ) end
  s.bulwark = nil
end
local function startBulwark( s, t )
  local w, m = ability_Branson_W_Shields, modifier_Branson_Passive
  s.bulwark = { ends = t + w.longest, rank = s.w.rank or 1, look = keepShowing( s, "branson_bulwark_" .. m.colours[ s.held ], s.id ) }
  show( s, "branson_roar", nil, s.id )
  local long = nAbility.GetRankedValue( w.taunt, s.bulwark.rank )
  for _, who in ipairs( near( s, nGameObject.GetPosition( s.id ), w.radius[ 1 ] ) ) do
    local key = tostring( who )
    if not nGameObject.IsStructure( who ) and m.CanMove( who ) and t >= ( s.immune[ key ] or 0 ) then
      s.immune[ key ] = t + long + w.immune
      local params = nTable.CreateTable()
      nTable.SetTableValue( params, "duration", long )
      nModifier.RequestModifier( who, s.id, m.tauntMod, s.p.snapshot, 1, kZeroVector, params )
    end
  end
end

-- ---- R: the spin ----
local function dropSpin( s )
  local x = s.spin
  if x == nil then return end
  for _, one in ipairs( x.shields or {} ) do
    if one.chain ~= nil then nEffect.DestroyEffect( one.object, false, one.chain ) end
    nObjectManager.RemoveObjectById( one.object )
  end
  if x.look ~= nil then nEffect.DestroyEffect( s.id, false, x.look ) end
  for _, token in ipairs( x.tokens or {} ) do nAttribute.RemoveAttributeModifier( s.id, token ) end
  s.spin = nil
end
local function startSpin( s, t )
  local r, m = ability_Branson_R_Spin, modifier_Branson_Passive
  endBulwark( s )
  m.Recall( s, false )
  local x = { rank = s.r.rank or 1, next = t, shields = {}, tokens = {}, at = t }
  for _, stat in ipairs( { "ImmuneToStunned", "ImmuneToKnockback" } ) do
    x.tokens[ #x.tokens + 1 ] = nAttribute.AddAttributeModifier( s.id, nAttributeType[ stat ], 1, nAttributeOp.kAdd )
  end
  s.spin = x
  local at = nGameObject.GetPosition( s.id )
  for kind = 1, 2 do
    local way = nVector.create( kind == 1 and 1 or -1, 0, 0 )   -- opposite each other
    local object = nObjectManager.CreateObject( m.orbits[ kind ], s.team, at, nMathUtil.GetQuaternionFromFacingAndPosition( way, at ), 1 )
    nLocomotion.AttachObject( object, s.id, kZeroVector, false, false, 0, false )
    x.shields[ kind ] = { object = object }
  end
  x.look = keepShowing( s, "branson_spin", s.id )
end
-- each shield takes its own resistance: Sentinel Armor, Sanctum Magic Resistance
local function shred( s, who, t )
  local r, m, key = ability_Branson_R_Spin, modifier_Branson_Passive, tostring( who )
  local had = s.shredded[ key ] or { who = who, much = 0 }
  s.shredded[ key ] = had
  local much = math.min( r.shredMost, had.much + r.shred )
  had.till = t + r.shredStays
  if much ~= had.much then
    for _, token in ipairs( had.tokens or {} ) do nAttribute.RemoveAttributeModifier( who, token ) end
    had.much, had.tokens = much, {}
    for kind = 1, 2 do had.tokens[ kind ] = nAttribute.AddAttributeModifier( who, nAttributeType[ m.shreds[ kind ] ], -much, nAttributeOp.kAdd ) end
  end
end
local function unshred( s, t )
  for key, had in pairs( s.shredded ) do
    if t >= had.till or not alive( had.who ) then
      if nObjectManager.IsValidObject( had.who ) then
        for _, token in ipairs( had.tokens or {} ) do nAttribute.RemoveAttributeModifier( had.who, token ) end
      end
      s.shredded[ key ] = nil
    end
  end
end
local function both( s, who, rRank, charge, times )
  local r, m = ability_Branson_R_Spin, modifier_Branson_Passive
  for kind = 1, 2 do
    if alive( who ) then m.Hit( s, who, r.me, nAbility.GetRankedValue( r.damage, rRank ) * charge * times, r.damageCoefficient * charge * times, kind ) end
  end
end
-- blast = false: he ran dry
local function endSpin( s, t, blast )
  local r, m, x = ability_Branson_R_Spin, modifier_Branson_Passive, s.spin
  if x == nil or x.ending ~= nil then return end
  x.ending, x.blast = t + r.hookTime, blast and s.charge > 0
  local at = nGameObject.GetPosition( s.id )
  for kind, one in ipairs( x.shields ) do                -- the turning ones make place for two that fly home
    nObjectManager.RemoveObjectById( one.object )
    local side = kind == 1 and 1 or -1
    local from = nVector.create( at.x + side * r.radius[ 1 ], at.y, at.z )
    one.object = nObjectManager.CreateObject( m.nouns[ kind ], s.team, from, kIdentityQuaternion, 1 )
    one.chain = nEffect.CreateEffect( true, m.chainFx, one.object, kZeroVector, kZeroVector, s.id, s.team, 0, s.id, kZeroVector, 0 )
    nLocomotion.AttachObject( one.object, s.id, nVector.create( side, 0, 1.5 ), false, false, r.hookTime, false )
  end
  for _, who in ipairs( near( s, nGameObject.GetPosition( s.id ), r.radius[ 1 ] ) ) do m.Hook( s, who, r.radius[ 1 ] / r.hookTime ) end
end
local function runSpin( s, t )
  local r, m, x = ability_Branson_R_Spin, modifier_Branson_Passive, s.spin
  if x == nil then return end
  local gone = t - x.at                                -- the match steps in frames, not exactly every 0.05 s
  x.at = t
  if x.ending ~= nil then
    if t < x.ending then return end
    if x.blast then
      local charge, at = s.charge, nGameObject.GetPosition( s.id )
      s.charge = 0
      show( s, "branson_blast", at )
      for _, who in ipairs( near( s, at, r.blastRadius ) ) do both( s, who, x.rank, charge, r.blastTimes ) end
    end
    dropSpin( s )
    return
  end
  s.charge = math.max( 0, s.charge - r.drain * gone )
  if t >= x.next then
    x.next = x.next + r.every
    if t < x.next then
      for _, who in ipairs( near( s, nGameObject.GetPosition( s.id ), r.radius[ 1 ] ) ) do
        both( s, who, x.rank, r.drain * r.every, 1 )
        shred( s, who, t )
      end
    end
  end
  if s.charge <= 0 then endSpin( s, t, false ) end
end

-- ---- the keys: every request of W or R turns "down" into "up" and back ----
M.Key = function( s, name, abilityRank )
  local t, key, m = now(), s[ name ], modifier_Branson_Passive
  key.rank = abilityRank
  if not key.down then
    key.down, key.since, key.used = true, t, false
    if name == "r" and s.spin == nil and s.charge >= ability_Branson_R_Spin.needs and alive( s.id ) and not m.Stunned( s.id ) and not s.pulling then
      key.used = true
      startSpin( s, t )
    end
    return
  end
  key.down = false
  if name == "r" then
    if key.used then endSpin( s, t, true ) end
  elseif s.bulwark ~= nil then
    endBulwark( s )
  elseif not key.used and t - key.since < ability_Branson_W_Shields.tap + 0.06 and s.shield == nil and s.spin == nil and not s.throwing and alive( s.id ) then
    s.held = 3 - s.held                                  -- a tap; locked while one is planted
    show( s, "branson_swap_" .. m.colours[ s.held ], nil, s.id )
  end
end
local function runKeys( s, t )
  local w, m = ability_Branson_W_Shields, modifier_Branson_Passive
  if s.w.down and not s.w.used and t - s.w.since >= w.tap + 0.05 and s.spin == nil and not s.pulling and not s.throwing and not m.Stunned( s.id ) then
    s.w.used = true
    startBulwark( s, t )
  end
  if s.bulwark ~= nil and ( t >= s.bulwark.ends or m.Stunned( s.id ) ) then endBulwark( s ) end
end

-- ---- damage: Bulwark and charge. This is asked before resistances ----
M[ nAbilityFns.ModifyDamageIncoming ] = function( p )
  local s = branson[ tostring( p.myObjectID ) ]
  if s == nil then return p.modifyDamage end
  local m, much = modifier_Branson_Passive, p.modifyDamage
  if much <= 0 or not nAbility.CheckDescriptors_AnyMatch( m.types[ s.held ], p.modifyDamageDescriptors ) then return much end
  if s.spin == nil and alive( s.id ) then
    local who, counts = p.modifyDamageAttacker, 1
    if who ~= nil and who ~= kObjIDNone and nObjectManager.IsValidObject( who ) and not nPlayer.IsPlayerControlledObject( who ) and not nGameObject.IsStructure( who ) then
      counts = m.fromOthers
    end
    s.charge = math.min( m.most, s.charge + counts * much / ( m.healthPerCharge * nGameObject.GetMaxHitPoints( s.id ) ) )
  end
  if s.bulwark ~= nil then
    local w = ability_Branson_W_Shields
    local stopped = much * nAbility.GetRankedValue( w.block, s.bulwark.rank )
    s.toHeal = ( s.toHeal or 0 ) + stopped * nAbility.GetRankedValue( w.heal, s.bulwark.rank )
    return much - stopped
  end
  return much
end

-- ---- resistances, Haste, speed, bar ----
local function stats( s )
  local m, bonus = modifier_Branson_Passive, {}
  for kind = 1, 2 do
    local own = s.stats[ "resist" .. kind ]
    bonus[ kind ] = nAttribute.GetAttributeValue( s.id, nAttributeType[ m.resists[ kind ] ] ) - ( own and own.amount or 0 )
      - nAttribute.GetBaseAttributeValue( s.id, nAttributeType[ m.resists[ kind ] ] )
  end
  local all = bonus[ 1 ] + bonus[ 2 ]
  for kind = 1, 2 do
    local want = s.spin ~= nil and all / 2 or ( kind == s.held and all or 0 )
    setStat( s, "resist" .. kind, m.resists[ kind ], want - bonus[ kind ] )
  end
  s.bonus = all
  setStat( s, "haste", "Haste", math.floor( s.charge * m.haste ) )
  setStat( s, "slower", "MovementSpeedPercentDecrease", s.bulwark ~= nil and ability_Branson_W_Shields.slow or 0 )
  setStat( s, "faster", "MovementSpeedPercentIncrease", s.spin ~= nil and ability_Branson_R_Spin.speed or 0 )
  setStat( s, "noAttack", "AutoAttackDisabled", ( s.bulwark ~= nil or s.spin ~= nil ) and 1 or 0 )
  local off = m.most - nGameObject.GetMaxResourcePoints( s.id )
  if math.abs( off ) > 0.5 then
    local had = s.stats.bar and s.stats.bar.amount or 0
    setStat( s, "bar", "MaxResourcePoints", had + off )
  end
  nGameObject.SetResourcePoints( s.id, s.charge )
end
-- the two shields on his arms are parts of his body (mod.json body): the held one lit, the other dark. A shield that
-- flies, stands or spins isn't on his arm (nGameObject.SetMaterialOnOrOff, as Moya's boomerang leaves her hand)
local function worn( s, t )
  local m, word = modifier_Branson_Passive, ""
  local on = {}
  for kind = 1, 2 do
    local here = s.spin == nil and not ( s.shield ~= nil and s.shield.kind == kind )
    on[ kind ] = here and ( s.held == kind and "lit" or "dim" ) or "none"
    word = word .. on[ kind ]
  end
  if word == s.wornAs and t - ( s.wornAt or 0 ) < 3 then return end   -- again now and then: his game may still have been loading
  s.wornAs, s.wornAt = word, t
  for kind = 1, 2 do
    nGameObject.SetMaterialOnOrOff( s.id, m.lit[ kind ], on[ kind ] == "lit" )
    nGameObject.SetMaterialOnOrOff( s.id, m.dim[ kind ], on[ kind ] == "dim" )
  end
end
-- he slams with the shield he isn't holding; while that one is planted, with the held one
M.SlamMove = function( id )
  local m = modifier_Branson_Passive
  local s = m.State( id )
  return m.slams[ s.shield ~= nil and 3 - s.held or s.held ]
end
-- which side stands forward
local function stance( s )
  local m, index = modifier_Branson_Passive, nOverrideAnimationIndex
  if s.stands == s.held then return end
  s.stands = s.held
  nGameObject.SetOverrideAnimationState( s.id, index.Idle, m.stands[ s.held ] )
  nGameObject.SetOverrideAnimationState( s.id, index.Move, m.runs[ s.held ] )
  nGameObject.SetOverrideAnimationState( s.id, index.MoveStop, m.stops[ s.held ] )
end
M.Tidy = function( s )
  s.stands = nil                                          -- set again when he is back
  wipeShield( s ) endBulwark( s ) dropSpin( s )
  s.w.down, s.r.down, s.throwing, s.pulling, s.toHeal = false, false, nil, nil, nil
end

-- while the shield is planted the Q slot holds "pull it back" (one press, no aiming)
local function slotQ( s )
  local back = s.shield ~= nil and s.shield.phase == "planted" and nGameObject.IsAlive( s.id )
  if back == ( s.backInSlot or false ) then return end
  s.backInSlot = back
  local player = nPlayer.GetPlayerIdForObject( s.id )
  if player == nil then return end
  if back then nPlayer.EnableAlternateAbility( player, nAbilitySlot.Q ) else nPlayer.DisableAlternateAbility( player, nAbilitySlot.Q ) end
end

-- his own screen: which icon colours to show
local function tell( s, t )
  local m = modifier_Branson_Passive
  local word = s.held .. ( s.shield ~= nil and s.shield.phase == "planted" and "p" or "-" ) .. ( s.charge >= ability_Branson_R_Spin.needs and "r" or "-" )
  if word == s.told and t - s.toldAt < 3 then return end      -- again now and then: his game may still have been loading
  local screen = nModifier.GetFirstModifierByGUID( s.id, m.screen )
  if screen == nil or screen == kObjIDNone then return end
  s.told, s.toldAt = word, t
  nAbility.SendMessageToClientAbility( screen, { eventID = "b_" .. word, forcefieldObject = s.id, forcefieldLocation = nGameObject.GetPosition( s.id ) } )
end

M.Step = function( s, t )
  local living = nGameObject.IsAlive( s.id )
  if s.alive and not living then
    s.charge = s.charge * modifier_Branson_Passive.deathKeeps
    modifier_Branson_Passive.Tidy( s )
  end
  s.alive = living
  if living then
    runKeys( s, t )
    runShield( s, t )
    runSpin( s, t )
    if ( s.toHeal or 0 ) >= 1 then
      nGameObject.HealDamage( s.p.snapshot, s.id, s.toHeal, 0, 0, false, false, false, false )
      s.toHeal = 0
    end
  end
  unshred( s, t )
  stats( s )
  worn( s, t )
  if alive( s.id ) then stance( s ) end
  slotQ( s )
  tell( s, t )
end
M[ nAbilityFns.Activate ] = function( p )
  nGameObject.SetResourcePoints( p.myObjectID, 0 )
end
M[ nAbilityFns.Tick ] = function( p )
  local m = modifier_Branson_Passive
  coroutine.yield()
  local s = m.State( p.myObjectID )
  s.p = p
  nModifier.RequestModifier( p.myObjectID, p.myObjectID, m.screen, p.snapshot, 1, kZeroVector, nil )
  while true do
    m.Step( s, nGameSimulator.GetGameTime() )
    nThread.WaitForXSeconds( m.every, kObjIDNone )
  end
end
M[ nAbilityFns.Deactivate ] = function( p )
  local s = branson[ tostring( p.myObjectID ) ]
  if s == nil then return end
  modifier_Branson_Passive.Tidy( s )
  unshred( s, 1e9 )
  branson[ tostring( p.myObjectID ) ] = nil
end
