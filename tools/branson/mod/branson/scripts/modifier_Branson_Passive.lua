-- Branson's passive, Vanguard's Resolve: all bonus Armor and Magic Resistance on the held shield, charge from blocking its damage type.
-- It is also his engine room: it runs the thrown shield, Bulwark and the spin, 20 times a second. One table per Branson: branson[ id ].
--   held 1 = Sentinel (physical, orange), 2 = Sanctum (magical, purple) - charge 0-100
--   shield = the thrown one { phase = out / planted / back } - twirl = Q is held, it circles - bulwark, spin = while they last - w, r = is the key down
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
M.healthPerCharge = 0.027    -- damage of the held type worth this part of his max Health (before resistances) = 1 charge. Tuned on his match of 2026-12-29: out of a fight, after an ult, with about 75 [M]; at 0.015 it was 136 (notes)
M.fromOthers = 0.4           -- minions and monsters count this much; shapers and towers fully
M.haste = { 10, 30 }         -- Haste at 100 charge, at level 1 and at level 20, even steps between (30 vim a point in the shop)
M.regen = 0.06               -- per 5 seconds this part of his max Health, x the part of it that is missing, x charge / 100
M.deathKeeps = 0.5
-- ===============================
M.duration = { 0 }
M.icon = "Heroes/Sculptor/branson/icons/branson_p.dds"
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
M.qBack = nUtil.SPID( "ability_Branson_Q_Back" )
M.hookMod = nUtil.SPID( "modifier_Branson_Hook" )
M.tauntMod = nUtil.SPID( "modifier_Branson_Taunt" )
M.slowMod = nUtil.SPID( "modifier_Branson_Slow" )
M.types = { nDescriptors.IsPhysicalDamage, nDescriptors.IsMagicalDamage }
M.resists = { "PhysicalDamageReduction", "MagicalDamageReduction" }
M.shreds = { "ArmorReductionPercentDecrease", "MagicResistReductionPercentDecrease" }
M.nouns = { nUtil.GetAsset( "branson_sentinel.Noun" ), nUtil.GetAsset( "branson_sanctum.Noun" ) }
M.arms = { nUtil.SPID( "branson_sentinel_arm" ), nUtil.SPID( "branson_sanctum_arm" ) }    -- the materials of the shields on his arms
M.auras = { nUtil.SPID( "branson_sentinel_aura" ), nUtil.SPID( "branson_sanctum_aura" ) } -- and of their auras
-- Raina's moves (mod.json moves), one set per held shield: that side stands forward, the other arm slams
M.stands = { nUtil.SPID( "branson_stand_sentinel" ), nUtil.SPID( "branson_stand_sanctum" ) }
M.runs = { nUtil.SPID( "branson_run_sentinel" ), nUtil.SPID( "branson_run_sanctum" ) }
M.stops = { nUtil.SPID( "branson_stop_sentinel" ), nUtil.SPID( "branson_stop_sanctum" ) }
M.twirls = { nUtil.SPID( "branson_twirl_sentinel" ), nUtil.SPID( "branson_twirl_sanctum" ) }   -- Q held: he turns, the other arm out with its shield on the chain
M.slams = { nUtil.SPID( "branson_slam_sentinel" ), nUtil.SPID( "branson_slam_sanctum" ) }
-- his free arm stretched to a shield, and how it folds once it has taken it: over his legs' own move. The same order as REACHES in make.js:
-- reachAt = degrees from straight ahead to the free arm's side
M.reachAt = { 0, 55, 105, 155, -50 }
M.reaches, M.tucks = {}, {}
for held, name in ipairs( { "sentinel", "sanctum" } ) do
  M.reaches[ held ], M.tucks[ held ] = {}, nUtil.SPID( "branson_tuck_" .. name )
  for i = 1, #M.reachAt do M.reaches[ held ][ i ] = nUtil.SPID( "branson_reach" .. i .. "_" .. name ) end
end
M.spinning = nUtil.SPID( "branson_spin_round" )   -- R: arms out, turning; the chains and their shields are parts of his body that only this move shows
M.round = 0.9                -- seconds for one turn (make.js: moves.spin_round)
M.carrier = nUtil.GetAsset( "Ability_Fireball.Noun" )   -- the unseen thing a flying shield hangs on
local function fx( name ) return nUtil.GetAsset( name .. ".ServerEventDef" ) end
-- the chain comes in M.chains lengths, M.chainStep metres apart, each with as many links as fit: so links keep their size
-- and new ones come out of his end [M]. The same numbers as CHAINS and STEP in make.js
M.chains, M.chainStep = 47, 1.3
M.chainLong, M.chainStepLong = 30, 6     -- after the 30th in bigger steps: 39 m, 45 m ... 141 m
-- the ground the big shield breaks: one picture for each of 16 directions, because a picture on the ground can't be turned later (make.js)
M.brokenWays, M.brokenFx, M.mendFx = 16, {}, {}
for i = 1, M.brokenWays do M.brokenFx[ i ], M.mendFx[ i ] = fx( "branson_broken_" .. i ), fx( "branson_mend_" .. i ) end
-- it comes out of the drum on his back, at the end that looks towards the shield [M: so his hands are free while he walks]
M.chainFx = { r = {}, l = {} }
for i = 1, M.chains do M.chainFx.r[ i ], M.chainFx.l[ i ] = fx( "branson_chain_r_" .. i ), fx( "branson_chain_l_" .. i ) end
M.drumTurn = { stands = 96, runs = 25 }     -- degrees his back is turned while he stands and runs, Sentinel held (Sanctum: the other way). Measured in his moves
M.colours = { "sentinel", "sanctum" }
M.foes = nBit.Or( nTargetType.EnemyPlayers, nTargetType.EnemyNPCs )
nAbility.RegisterAbility( "modifier_Branson_Passive" )

M[ nAbilityFns.TranslateToken ] = function( p )
  local m, s = modifier_Branson_Passive, branson and branson[ tostring( p.myObjectID ) ]
  p.translatedToken = 0
  if p.token == "haste" then p.translatedToken = m.HasteAt( p.myObjectID )
  elseif p.token == "regen" then p.translatedToken = m.regen * 100
  elseif p.token == "basic" then p.translatedToken = ability_Branson_Basic.fullCharge * 100
  elseif p.token == "charge" then p.translatedToken = s and s.charge or nGameObject.GetResourcePoints( p.myObjectID ) end
  return p.translatedToken
end

branson = branson or {}
M.State = function( id )
  local s = branson[ tostring( id ) ]
  if s == nil then
    s = { id = id, team = nGameObject.GetTeam( id ), held = 1, charge = 0, stats = {}, shredded = {}, w = {}, r = {}, q = {}, alive = true }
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
-- his Haste at 100 charge, at his level
M.HasteAt = function( id )
  local first, last = M.haste[ 1 ], M.haste[ 2 ]
  local level = id ~= nil and id ~= kObjIDNone and nGameObject.GetPlayerLevel( id ) or 1
  return first + ( last - first ) * math.max( 0, math.min( 19, level - 1 ) ) / 19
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
-- the target hangs on what pulls it (the thing the shield flies on, or himself), so both move as one
--   on = that thing, x, y, z = its place next to it, ease = seconds to get to that place, long = seconds until it is let go
--   stop = where it is then, to the point: at 90 m/s it moves 3 m from one frame to the next (nil: where it happens to be)
M.Hook = function( s, who, on, x, y, z, ease, long, stop )
  local m, q = modifier_Branson_Passive, ability_Branson_Q_Slam
  if not alive( who ) or not m.CanMove( who ) then return false end
  if flat( nGameObject.GetPosition( s.id ), nGameObject.GetPosition( who ) ) <= q.dropAt + 0.2 then return true end       -- already with him
  s.hooks = s.hooks or {}
  s.hooks[ tostring( who ) ] = { on = on, x = x, y = y, z = z, ease = ease, long = math.max( 0.05, long ), stop = stop }
  nModifier.RequestModifier( who, s.id, m.hookMod, s.p.snapshot, 1, kZeroVector, nil )
  show( s, "branson_pull_hit", nil, who )
  return true
end

-- ---- the thrown shield ----
-- how it has to be turned so that its front looks towards way: the front is on the right of what the game calls ahead
local function turned( way, at ) return nMathUtil.GetQuaternionFromFacingAndPosition( nVector.create( -way.y, way.x, 0 ), at ) end
-- the broken ground under it; mend = it fades now
local function breakGround( s, x )
  local m = modifier_Branson_Passive
  local i = math.floor( math.atan2( x.way.x, -x.way.y ) / math.pi * m.brokenWays + 0.5 ) % m.brokenWays + 1
  x.brokenWay = i
  x.broken = nEffect.CreateEffect( true, m.brokenFx[ i ], kObjIDNone, x.pos, kZeroVector, s.id, s.team, 0, kObjIDNone, kZeroVector, 0 )
end
local function mendGround( s, x )
  if x.broken == nil then return end
  nEffect.DestroyEffect( kObjIDNone, false, x.broken ) x.broken = nil
  nEffect.CreateEffect( false, modifier_Branson_Passive.mendFx[ x.brokenWay ], kObjIDNone, x.pos, kZeroVector, s.id, s.team, 0, kObjIDNone, kZeroVector, 0 )
end
local function size( x, much )
  if x.object ~= nil and x.size ~= much then x.size = much nGameObject.SetScale( x.object, much ) end
end
-- Q's cooldown starts when he has the shield again [M], however it came: pulled, by itself, too far away, R, his death
-- extra = seconds until the shield is home: from the pull on the icon is grey and counts down, so nobody presses Q for nothing [M]
local function coolQ( s, qRank, extra )
  local q = ability_Branson_Q_Slam
  local wait = nAbility.GetRankedValue( q.cooldown, qRank ) / ( 1 + q.hasteCoefficient * nAttribute.GetAttributeValue( s.id, nAttributeType.Haste ) / 100 )
  nAbility.SetCooldownRemaining( s.id, wait + ( extra or 0 ), q.me )
end
local function wipeShield( s )
  local x = s.shield
  if x == nil then return end
  mendGround( s, x )
  if x.chain ~= nil then nEffect.DestroyEffect( s.id, false, x.chain ) x.chain = nil end
  if x.trail ~= nil and x.object ~= nil then nEffect.DestroyEffect( x.object, false, x.trail ) x.trail = nil end
  if x.object ~= nil then nObjectManager.RemoveObjectById( x.object ) x.object = nil end
  s.shield = nil
  if x.rank ~= nil and nObjectManager.IsValidObject( s.id ) then coolQ( s, x.rank ) end
end
M.WipeShield = wipeShield
-- the unseen thing that flies in a straight line; every player's game moves it itself. Shields and hooked enemies hang on one
local function carrier( s, from, way, far, speed )
  local m = modifier_Branson_Passive
  local shot = nProjectile.SpawnProjectile( m, s.p, s.p.snapshot, m.carrier, s.id, from, way, far, 0, kNullAsset, kNullAsset, kNullAsset, speed,
    0, 0, 0, 0, 0, 0, 0, nil, 1, 1, nProjectileFlags.NoForwardOffset )
  return shot and nProjectile.GetProjectileObject( shot )
end
local function fly( s, x, from, to, speed )
  local m = modifier_Branson_Passive
  local lift = x.lift or m.lift
  from, to = nVector.create( from.x, from.y, from.z + lift ), nVector.create( to.x, to.y, to.z + lift )
  local far = math.max( 0.1, flat( from, to ) )
  local way = nVector.create( ( to.x - from.x ) / far, ( to.y - from.y ) / far, 0 )
  if x.object == nil then x.object = nObjectManager.CreateObject( m.nouns[ x.kind ], s.team, from, turned( way, from ), 1 ) end
  x.carrier = carrier( s, from, way, far, speed )
  if x.carrier ~= nil and x.carrier ~= kObjIDNone then nLocomotion.AttachObject( x.object, x.carrier, kZeroVector, false, false, 0, false ) end
  return far / speed
end
-- Q: from behind and above him in a bow down to where it lands
local function lob( s, x, way, to )
  local m, q, me = modifier_Branson_Passive, ability_Branson_Q_Slam, nGameObject.GetPosition( s.id )
  local from = nVector.create( me.x - way.x * q.leaveBack, me.y - way.y * q.leaveBack, me.z + q.leaveUp )
  to = nVector.create( to.x, to.y, to.z + q.bigLift )
  x.object = nObjectManager.CreateObject( m.nouns[ x.kind ], s.team, from, turned( way, from ), 1 )
  x.way = way
  local shot = nProjectile.SpawnLobbedProjectile( m, s.p, s.p.snapshot, m.carrier, s.id, from, to, q.bow, q.flight, 0, 0, kNullAsset, kNullAsset, kNullAsset, 0, 0, 0, 0, nil, 1, 1, nProjectileFlags.Piercing )
  x.carrier = shot and nProjectile.GetProjectileObject( shot )
  if x.carrier ~= nil and x.carrier ~= kObjIDNone then nLocomotion.AttachObject( x.object, x.carrier, kZeroVector, false, false, 0, false ) end
  return q.flight
end
-- the chain with as many links as its length needs now
local function runChain( s, x )
  local m = modifier_Branson_Passive
  if x == nil or x.object == nil then return end
  local far = flat( nGameObject.GetPosition( x.object ), nGameObject.GetPosition( s.id ) )
  local size, first = math.floor( far / m.chainStep + 0.5 ), m.chainLong * m.chainStep
  if size > m.chainLong then size = m.chainLong + math.floor( ( far - first ) / m.chainStepLong + 0.5 ) end
  size = math.max( 1, math.min( m.chains, size ) )
  -- which end of the drum: the one nearer to the shield. It only changes when that is clear, so it never flickers
  local me, face, at = nGameObject.GetPosition( s.id ), nGameObject.GetFacing( s.id ), nGameObject.GetPosition( x.object )
  local runs = x.walked ~= nil and flat( x.walked, me ) > 0.05
  x.walked = me
  local turn = math.rad( runs and m.drumTurn.runs or m.drumTurn.stands ) * ( s.held == 1 and 1 or -1 )
  local dx, dy = ( at.x - me.x ) / math.max( 0.01, far ), ( at.y - me.y ) / math.max( 0.01, far )
  local right = ( dx * face.y - dy * face.x ) * math.cos( turn ) + ( dx * face.x + dy * face.y ) * math.sin( turn )
  local side = x.drum
  if side == nil or math.abs( right ) > 0.25 then side = right > 0 and "r" or "l" end
  if x.chain ~= nil and size == x.links and side == x.drum then return end
  x.drum = side
  local old = x.chain
  x.links = size
  x.chain = nEffect.CreateEffect( true, m.chainFx[ side ][ size ], s.id, kZeroVector, kZeroVector, s.id, s.team, 0, x.object, kZeroVector, 0 )   -- it plays on him: on the shield it was gone once that left the screen [M]
  if old ~= nil then nEffect.DestroyEffect( s.id, false, old ) end
end
-- ---- walls: his chain, and he on it, only go straight over ground one can walk on [M: not a man who jumps walls] ----
-- how many metres of the straight line from where id stands towards way are free of walls, far at most. The game's own way (ability_Weaver_Q_Shingeki):
-- an unseen scout that bumps into nobody slides ahead, and the game says at once where a wall will stop it.
-- (Not nLocomotion.GetClosestPosition or FindFurthestValidPositionInDirection: bodies count as walls there, or walls with ground behind them don't)
M.scout = nUtil.GetAsset( "LuaJobObjectWithLocomotion.Noun" )
M.Free = function( id, way, far )
  local at = nGameObject.GetPosition( id )
  local scout = nObjectManager.CreateObject( modifier_Branson_Passive.scout, nGameObject.GetTeam( id ), at, kIdentityQuaternion, 1 )
  nGameObject.SetNavCollision( scout, false )
  local slides, wall, last = nLocomotion.SlideInDirection( scout, nVector.create( way.x, way.y, 0 ), far, 80, false, false )
  nObjectManager.RemoveObjectById( scout )
  if not slides then return 0 end
  return wall and last ~= nil and math.min( far, flat( at, last ) ) or far
end
-- who stands on the line from a to b between the two shares of it, within width
local function inHook( s, from, to, far, wide )
  -- the box begins at from (the shield when it was pulled) and reaches far metres towards to
  local q, list = ability_Branson_Q_Slam, {}
  wide = wide or q.hookWide                              -- R's are wider
  local dx, dy = to.x - from.x, to.y - from.y
  local long = math.max( 0.01, math.sqrt( dx * dx + dy * dy ) )
  dx, dy = dx / long, dy / long
  local middle = nVector.create( from.x + dx * far / 2, from.y + dy * far / 2, from.z )
  for _, who in ipairs( near( s, middle, far / 2 + wide + q.body ) ) do
    local at = nGameObject.GetPosition( who )
    local ax, ay = at.x - from.x, at.y - from.y
    local along, side = ax * dx + ay * dy, math.abs( ax * dy - ay * dx )
    if nPlayer.IsPlayerControlledObject( who ) and along >= -q.body and along <= far + q.body and side <= wide + q.body then list[ #list + 1 ] = who end
  end
  return list
end
-- the shield takes who along: just in front of it on his side, where the pull ends at dropAt from him
local function take( s, x, who, ease )
  local m, q = modifier_Branson_Passive, ability_Branson_Q_Slam
  x.hooked[ tostring( who ) ] = true
  if x.carrier == nil or x.carrier == kObjIDNone then return end
  local at, dx, dy = nGameObject.GetPosition( who ), x.to.x - x.from.x, x.to.y - x.from.y
  local far = math.max( 0.01, math.sqrt( dx * dx + dy * dy ) )
  dx, dy = dx / far, dy / far
  local side = ( at.x - x.from.x ) * -dy + ( at.y - x.from.y ) * dx       -- left or right of the line, a little of it stays
  local wide = x.wide or q.hookWide
  side = math.max( -wide, math.min( wide, side ) ) * 0.6
  local long, along = x.long, ( at.x - x.from.x ) * dx + ( at.y - x.from.y ) * dy
  local left = far - along
  local free = left > 0.5 and m.Free( who, nVector.create( dx, dy, 0 ), left ) or left
  if free < left then long = math.min( long, math.max( 0, along + free - q.ahead ) / q.returnSpeed ) end   -- let go at the first wall on their way; the shield flies on [M]
  local gone = q.returnSpeed * long + q.ahead
  local stop = nVector.create( x.from.x + dx * gone - dy * side, x.from.y + dy * gone + dx * side, at.z )
  long = long - ( now() - x.start )
  if long > 0.03 or ( free >= left and left > 0.3 ) then
    m.Hook( s, who, x.carrier, dx * q.ahead - dy * side, dy * q.ahead + dx * side, -( x.lift or m.lift ), ease, long, stop )
  end
end
-- part = how much of Q's damage the slam has left (nil: all)
M.Throw = function( s, way, far, qRank, part )
  local from = nGameObject.GetPosition( s.id )
  far = math.max( 1, M.Free( s.id, way, far ) )                            -- it lands just before a wall
  local to = nVector.create( from.x + way.x * far, from.y + way.y * far, from.z )
  local x = { phase = "out", kind = 3 - s.held, from = from, pos = to, rank = qRank, start = now(), type = 3 - s.held, times = stronger( s, ability_Branson_Q_Slam.fullCharge ) * ( part or 1 ) }
  s.shield = x
  x.long = lob( s, x, way, to )
end
-- hook = false: it only comes home (his death, R)
M.Reach = function( s, spot )
  local m = modifier_Branson_Passive
  local me, face = nGameObject.GetPosition( s.id ), nGameObject.GetFacing( s.id )
  local dx, dy = spot.x - me.x, spot.y - me.y
  local side = ( dx * face.y - dy * face.x ) * ( s.held == 2 and 1 or -1 )       -- to the side of the arm without a shield
  local at = math.deg( math.atan2( side, dx * face.x + dy * face.y ) )
  if at < -110 then at = at + 360 end                                            -- behind him on the other side: over the free shoulder
  local best = 1
  for i, a in ipairs( m.reachAt ) do if math.abs( a - at ) < math.abs( m.reachAt[ best ] - at ) then best = i end end
  nGameObject.SetOverlayAnimationState( s.id, m.reaches[ s.held ][ best ] )
  return best
end
M.Recall = function( s, hook )
  local q, x = ability_Branson_Q_Slam, s.shield
  if x == nil or x.phase == "back" then return end
  if not hook then
    wipeShield( s )
  else
    local me = nGameObject.GetPosition( s.id )
    local far = math.max( 0.01, flat( me, x.pos ) )
    local short = math.min( far * 0.9, q.dropAt + q.ahead ) / far          -- it stops where those it brings are let go
    x.phase, x.start, x.from, x.hooked = "back", now(), x.pos, {}
    x.to = nVector.create( me.x + ( x.pos.x - me.x ) * short, me.y + ( x.pos.y - me.y ) * short, me.z )
    mendGround( s, x )
    x.long = fly( s, x, x.from, x.to, q.returnSpeed )
    if x.rank ~= nil then coolQ( s, x.rank, x.long + q.shrinking ) end
    for _, who in ipairs( inHook( s, x.from, x.to, q.hookLong ) ) do take( s, x, who, q.scoop ) end   -- those next to it on his side go first
    if alive( s.id ) then x.reached = modifier_Branson_Passive.Reach( s, x.from ) end
  end
end
-- he pressed for it: now, or as soon as it can (runShield looks 20 times a second), so a press is never lost
M.PullBack = function( s )
  if s.shield ~= nil and s.shield.phase == "planted" then s.shield.wanted = true end
end
local function runShield( s, t )
  local q, m, x = ability_Branson_Q_Slam, modifier_Branson_Passive, s.shield
  if x == nil then return end
  runChain( s, x )
  if x.phase == "out" then
    local left = x.long - ( t - x.start )
    if left < q.growing then size( x, q.big - ( q.big - 1 ) * math.max( 0, left / q.growing ) ) end
    if t - x.start >= x.long then
      x.phase, x.at = "planted", t
      nLocomotion.DetachObject( x.object )
      nGameObject.SetPosition( x.object, nVector.create( x.pos.x, x.pos.y, x.pos.z + q.bigLift ) )
      x.settled = 0
      x.lift = q.bigLift
      breakGround( s, x )
      show( s, "branson_plant", x.pos )
      for _, who in ipairs( near( s, x.pos, q.radius[ 1 ] ) ) do
        show( s, "branson_hit_" .. m.colours[ x.type ], nil, who )
        m.Hit( s, who, q.me, nAbility.GetRankedValue( q.damage, x.rank ) * x.times, q.damageCoefficient * x.times, x.type )
      end
    end
  elseif x.phase == "planted" then
    -- a player's screen can stop it up to 2 m too high (seen): it is a moment behind and hasn't come all the way down. So it is put there again: three times
    -- at once, each a little lower (a move of 1 cm is not always sent), then every half second, 6 cm down and up: a screen that hangs misses the first three (seen, about 1 throw in 13)
    if t - x.at >= ( x.settled < 3 and 0.05 + 0.15 * x.settled or 0.5 * x.settled - 1 ) then
      x.settled = x.settled + 1
      nGameObject.SetPosition( x.object, nVector.create( x.pos.x, x.pos.y, x.pos.z + q.bigLift - ( x.settled <= 3 and 0.1 * x.settled or 0.3 + 0.06 * ( x.settled % 2 ) ) ) )
    end
    if x.wanted and t - x.at >= q.stuck and s.bulwark == nil and not s.pulling then
      m.Recall( s, true )
    elseif not s.pulling and flat( nGameObject.GetPosition( s.id ), x.pos ) > q.chain then      -- the chain is at its end [M]
      m.Recall( s, true )
    elseif not s.pulling and t - x.at >= q.planted then
      m.Recall( s, true )
    end
  else
    local share = math.min( 1, ( t - x.start ) / math.max( 0.01, x.long ) )
    local soon = math.min( 1, share + 0.5 * m.every / math.max( 0.01, x.long ) )     -- it moves on until the next look
    if x.home == nil then
      for _, who in ipairs( inHook( s, x.from, x.to, soon * flat( x.from, x.to ) + q.hookLong ) ) do
        if not x.hooked[ tostring( who ) ] then take( s, x, who, q.scoop ) end
      end
      if share >= 1 then x.home = t nLocomotion.DetachObject( x.object ) end
    else                                                 -- it is there: small again, and back on his arm
      local done = ( t - x.home ) / q.shrinking
      if done >= 1 then
        wipeShield( s )
        if alive( s.id ) and s.spin == nil and s.twirl == nil and not s.throwing then nGameObject.SetOverlayAnimationState( s.id, m.tucks[ s.held ] ) end
      else
        -- up to the hand that takes it. Not on the way (AttachObject's ease): that holds back all of it, and it trails 9 m behind those it hooked
        size( x, q.big - ( q.big - 1 ) * done )
        nGameObject.SetPosition( x.object, nVector.create( x.to.x, x.to.y, x.to.z + ( x.lift or m.lift ) + q.toHand * math.min( 1, done + 0.5 * m.every / q.shrinking ) ) )
      end
    end
  end
end
-- the way from him to aim (the cursor); the way he looks when it is on him
M.Way = function( s, aim )
  local at, face = nGameObject.GetPosition( s.id ), nGameObject.GetFacing( s.id )
  local dx, dy = face.x, face.y
  if aim ~= nil and ( aim.x - at.x ) ^ 2 + ( aim.y - at.y ) ^ 2 > 0.1 then dx, dy = aim.x - at.x, aim.y - at.y end
  local long = math.max( 0.01, math.sqrt( dx * dx + dy * dy ) )
  return at, dx / long, dy / long
end
M.TurnTo = function( s, aim )
  local at, x, y = modifier_Branson_Passive.Way( s, aim )
  nLocomotion.TurnToFacePosition( s.id, nVector.create( at.x + x * 5, at.y + y * 5, at.z ) )
end
-- E: everyone in the half circle from him towards aim, the middle of its flat side on him [M]
M.Smash = function( s, eRank, aim )
  local e, m = ability_Branson_E_Pull, modifier_Branson_Passive
  local at, x, y = m.Way( s, aim )
  local times, far = stronger( s, e.fullCharge ), e.radius[ 1 ]
  local slower = nAbility.GetRankedValue( e.slow, eRank ) + nAbility.GetRankedValue( e.slowCharged, eRank ) * s.charge / m.most
  local function spot( ahead, side ) return nVector.create( at.x + x * ahead - y * side, at.y + y * ahead + x * side, at.z ) end
  show( s, "branson_smash", spot( far * 0.45, 0 ) )
  for i = 0, 8 do local a = ( i / 8 - 0.5 ) * math.pi show( s, "branson_smash_edge", spot( math.cos( a ) * far, math.sin( a ) * far ) ) end   -- its rim, so he sees what it covers
  for _, side in ipairs{ -0.5, 0.5 } do show( s, "branson_smash_edge", spot( 0, side * far ) ) end
  for _, who in ipairs( near( s, at, far ) ) do
    local to = nGameObject.GetPosition( who )
    if ( to.x - at.x ) * x + ( to.y - at.y ) * y >= -0.75 then        -- half a body over the flat side still counts, as at the rim
      show( s, "branson_hit_" .. m.colours[ 3 - s.held ], nil, who )
      m.Hit( s, who, e.me, nAbility.GetRankedValue( e.damage, eRank ) * times, e.damageCoefficient * times, 3 - s.held )
      if nGameObject.IsAlive( who ) and not nGameObject.IsStructure( who ) then
        local params = nTable.CreateTable()
        nTable.SetTableValue( params, "duration", e.slowLong )
        nTable.SetTableValue( params, "slower", slower )
        nModifier.RequestModifier( who, s.id, m.slowMod, s.p.snapshot, 1, kZeroVector, params )
      end
    end
  end
end
-- Levelling an ability for the first time with its key makes the player's own game cast it too, about 0.1 s later (seen 2027-01-01: E, 94 ms). Not meant, so not heard.
-- Looked at 20 times a second; a rank not seen yet is a new one too
M.learnedFor = 0.4
M.Ranks = function( s, t )
  s.ranks = s.ranks or {}
  for _, one in ipairs{ ability_Branson_Q_Slam.me, ability_Branson_E_Pull.me } do
    local key, rank = tostring( one ), nAbility.GetAbilityRank( s.id, one ) or 0
    local had = s.ranks[ key ]
    if had == nil then s.ranks[ key ] = { rank = rank, at = -9 }
    elseif had.rank ~= rank then s.ranks[ key ] = { rank = rank, at = had.rank == 0 and t or -9 } end
  end
end
M.JustLearned = function( s, one )
  local m, t = modifier_Branson_Passive, now()
  m.Ranks( s, t )
  return t - s.ranks[ tostring( one ) ].at < m.learnedFor
end
M.Silenced = function( id ) return ( nAttribute.GetAttributeValue( id, nAttributeType.Silence ) or 0 ) > 0 end

-- ---- W: tap = swap, hold = Bulwark ----
local function endBulwark( s )
  local b, w, m = s.bulwark, ability_Branson_W_Shields, modifier_Branson_Passive
  if b == nil then return end
  if b.look ~= nil then nEffect.DestroyEffect( s.id, false, b.look ) end
  s.bulwark, s.w.down = nil, false
  nAbility.SetCooldownRemaining( s.id, nAbility.GetRankedValue( w.cooldown, b.rank ) / ( 1 + w.hasteCoefficient * nAttribute.GetAttributeValue( s.id, nAttributeType.Haste ) / 100 ), w.me )
  for _, who in pairs( b.taunted ) do                     -- the taunt ends with the hold
    local one = nObjectManager.IsValidObject( who ) and nModifier.GetFirstModifierByGUIDAndCaster( who, m.tauntMod, s.id )
    if one and one ~= kObjIDNone then nModifier.SetRemainingDuration( one, 0.01 ) end
  end
end
-- who is in reach and may be taunted: also those who walk in while he holds [M], for what is left of the hold
local function tauntNear( s, t )
  local w, m, b = ability_Branson_W_Shields, modifier_Branson_Passive, s.bulwark
  local left = b.ends - t
  if left < 0.1 then return end
  for _, who in ipairs( near( s, nGameObject.GetPosition( s.id ), w.radius[ 1 ] ) ) do
    local key = tostring( who )
    if b.taunted[ key ] == nil and not nGameObject.IsStructure( who ) and m.CanMove( who ) then
      b.taunted[ key ] = who
      local params = nTable.CreateTable()
      nTable.SetTableValue( params, "duration", left )
      nModifier.RequestModifier( who, s.id, m.tauntMod, s.p.snapshot, 1, kZeroVector, params )
    end
  end
end
local function startBulwark( s, t )
  local w, m = ability_Branson_W_Shields, modifier_Branson_Passive
  s.bulwark = { blocked = 0, taunted = {}, ends = t + nAbility.GetRankedValue( w.taunt, s.w.rank or 1 ) + w.tauntCharged * s.charge / m.most, rank = s.w.rank or 1, look = keepShowing( s, "branson_bulwark_" .. m.colours[ s.held ], s.id ) }
  tauntNear( s, t )
end

-- ---- Q held: the shield circles, the reach grows ----
local function endTwirl( s )
  local x = s.twirl
  if x == nil then return end
  if x.look ~= nil then nEffect.DestroyEffect( s.id, false, x.look ) end
  s.twirl, s.throwing = nil, nil
end
local function reachOf( s, t )
  local q = ability_Branson_Q_Slam
  return q.reach + ( q.range[ 1 ] - q.reach ) * math.min( 1, ( t - s.twirl.since ) / q.grow )
end
local function startTwirl( s, t )
  local m = modifier_Branson_Passive
  if s.twirl ~= nil or s.shield ~= nil or s.bulwark ~= nil or s.spin ~= nil or s.pulling or s.throwing or not alive( s.id ) or m.Stunned( s.id ) or m.Silenced( s.id ) then return false end
  local kind = 3 - s.held
  s.twirl = { since = t, next = t + ability_Branson_Q_Slam.every, hits = 0, kind = kind, rank = s.q.rank or 1, look = keepShowing( s, "branson_twirl_" .. m.colours[ kind ], s.id ) }
  s.throwing = true                                      -- no W, E or swap in it
  return true
end
-- what one hit of the spin spends of Q's damage: all of them together are Q.spinShare
M.SpinHit = function()
  local q = ability_Branson_Q_Slam
  return q.spinShare / math.floor( q.hold / q.every + 0.01 )
end
-- let go: to the cursor, or as far towards it as the reach has grown. No cursor (the press got lost): ahead, all the way
M.Fling = function( s, spot )
  local q, m, t = ability_Branson_Q_Slam, modifier_Branson_Passive, now()
  local x, me, face = s.twirl, nGameObject.GetPosition( s.id ), nGameObject.GetFacing( s.id )
  if x == nil then return end
  local reach = reachOf( s, t )
  local dx, dy = face.x * reach, face.y * reach
  if spot ~= nil then dx, dy = spot.x - me.x, spot.y - me.y end
  local far = math.sqrt( dx * dx + dy * dy )
  if far < 0.1 then dx, dy, far = face.x, face.y, 1 end
  dx, dy = dx / far, dy / far
  endTwirl( s )
  nLocomotion.TurnToFacePosition( s.id, nVector.create( me.x + dx * 5, me.y + dy * 5, me.z ) )
  nGameObject.SetOverlayAnimationState( s.id, m.slams[ s.held ] )
  m.Throw( s, nVector.create( dx, dy, 0 ), math.max( q.nearest, math.min( reach, far ) ), x.rank, 1 - x.hits * m.SpinHit() )
  nAbility.SetCooldownRemaining( s.id, q.flight + q.stuck, m.qBack )      -- the slot shows how long it is stuck
end
local function runTwirl( s, t )
  local q, m, x = ability_Branson_Q_Slam, modifier_Branson_Passive, s.twirl
  if x == nil then return end
  if m.Stunned( s.id ) then
    endTwirl( s )
    nAbility.SetCooldownRemaining( s.id, q.stunned, q.me )
    return
  end
  if t >= x.next and ( x.hits + 1 ) * q.every <= q.hold + 0.01 then
    x.next, x.hits = x.next + q.every, x.hits + 1
    local times = stronger( s, q.fullCharge ) * m.SpinHit()
    for _, who in ipairs( near( s, nGameObject.GetPosition( s.id ), q.spinRadius ) ) do
      show( s, "branson_spin_hit", nil, who )
      m.Hit( s, who, q.me, nAbility.GetRankedValue( q.damage, x.rank ) * times, q.damageCoefficient * times, x.kind )
    end
  end
  if t - x.since > q.hold + 0.4 then m.Fling( s, nil ) end                -- the launcher's press at q.hold never came
end

-- ---- R: the spin ----
local function dropSpin( s )
  local x = s.spin
  if x == nil then return end
  for _, one in ipairs( x.shields or {} ) do
    if one.chain ~= nil then nEffect.DestroyEffect( s.id, false, one.chain ) end
    nObjectManager.RemoveObjectById( one.object )
  end
  for _, look in ipairs( x.looks or {} ) do nEffect.DestroyEffect( s.id, false, look ) end
  for _, token in ipairs( x.tokens or {} ) do nAttribute.RemoveAttributeModifier( s.id, token ) end
  s.spin = nil
end
local function startSpin( s, t )
  local r, m = ability_Branson_R_Spin, modifier_Branson_Passive
  endBulwark( s )
  endTwirl( s )
  m.Recall( s, false )
  local x = { rank = s.r.rank or 1, next = t, shields = {}, tokens = {}, at = t }
  for _, stat in ipairs( { "ImmuneToStunned", "ImmuneToKnockback" } ) do
    x.tokens[ #x.tokens + 1 ] = nAttribute.AddAttributeModifier( s.id, nAttributeType[ stat ], 1, nAttributeOp.kAdd )
  end
  x.began = t
  s.spin = x
  x.looks = { keepShowing( s, "branson_spin", s.id ), keepShowing( s, "branson_spin_arms", s.id ) }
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
-- amount and coefficient of EACH type
local function both( s, who, amount, coefficient )
  local r, m = ability_Branson_R_Spin, modifier_Branson_Passive
  for kind = 1, 2 do
    if alive( who ) then m.Hit( s, who, r.me, amount, coefficient, kind ) end
  end
end
-- R's shields on their way home: each takes who it runs into (hooked is shared, so nobody hangs on both)
local function runHooks( s, x, t )
  local q = ability_Branson_Q_Slam
  for _, one in ipairs( x.shields ) do
    local share = math.min( 1, ( t - one.start ) / math.max( 0.01, one.long ) )
    local soon = math.min( 1, share + 0.5 * modifier_Branson_Passive.every / math.max( 0.01, one.long ) )
    if one.home == nil then
      for _, who in ipairs( inHook( s, one.from, one.to, soon * flat( one.from, one.to ) + q.hookLong, one.wide ) ) do
        if not one.hooked[ tostring( who ) ] then take( s, one, who, q.scoop ) end
      end
      if share >= 1 then one.home = t nLocomotion.DetachObject( one.object ) end
    end
    runChain( s, one )
  end
end
-- blast = false: he ran dry
local function endSpin( s, t, blast )
  local r, m, x = ability_Branson_R_Spin, modifier_Branson_Passive, s.spin
  if x == nil or x.ending ~= nil then return end
  x.ending, x.blast = t + r.hookTime, blast and s.charge > 0
  s.toHeal, x.heal = ( s.toHeal or 0 ) + ( x.heal or 0 ), 0
  local at = nGameObject.GetPosition( s.id )
  local face, turned = nGameObject.GetFacing( s.id ), ( t - x.began ) / m.round * 2 * math.pi
  -- [M] the two shields come back in a straight line from where they are, as Q's does, and hook who is in their way: the same catch, wider
  local hooked, q = {}, ability_Branson_Q_Slam
  for kind = 1, 2 do                                     -- those on his arms make place for two that fly home
    local side = kind == 1 and 1 or -1                   -- Sentinel is on his right
    local dx, dy = face.y * side, -face.x * side
    dx, dy = dx * math.cos( turned ) - dy * math.sin( turned ), dx * math.sin( turned ) + dy * math.cos( turned )
    local far, stop = r.radius[ 1 ], q.dropAt + q.ahead
    local one = { kind = kind, start = t, hooked = hooked, wide = r.hookWide,
      from = nVector.create( at.x + dx * far, at.y + dy * far, at.z ), to = nVector.create( at.x + dx * stop, at.y + dy * stop, at.z ) }
    x.shields[ kind ] = one
    one.long = fly( s, one, one.from, one.to, q.returnSpeed )
    runChain( s, one )
  end
  runHooks( s, x, t )
end
local function runSpin( s, t )
  local r, m, x = ability_Branson_R_Spin, modifier_Branson_Passive, s.spin
  if x == nil then return end
  local gone = t - x.at                                -- the match steps in frames, not exactly every 0.05 s
  x.at = t
  if x.ending ~= nil then
    runHooks( s, x, t )
    if t < x.ending then return end
    if x.blast then
      local charge, at = s.charge, nGameObject.GetPosition( s.id )
      s.charge = 0
      show( s, "branson_blast", at )
      for _, who in ipairs( near( s, at, r.blastRadius ) ) do both( s, who, nAbility.GetRankedValue( r.blast, x.rank ) * charge, r.blastCoefficient ) end
    end
    dropSpin( s )
    return
  end
  local spent = math.min( s.charge, r.drain * gone )
  s.charge = s.charge - spent
  x.heal = ( x.heal or 0 ) + spent * nAbility.GetRankedValue( r.heals, x.rank ) / 100 * nGameObject.GetMaxHitPoints( s.id )
  if t >= x.next then
    x.next = x.next + r.every
    s.toHeal, x.heal = ( s.toHeal or 0 ) + x.heal, 0       -- in the beat of the hits, so every heal is a number one can see
    show( s, "branson_spin_heal", nil, s.id )
    if t < x.next then
      local inside = near( s, nGameObject.GetPosition( s.id ), r.radius[ 1 ] )
      for _, who in ipairs( inside ) do
        both( s, who, nAbility.GetRankedValue( r.damage, x.rank ), r.damageCoefficient )
        shred( s, who, t )
      end
    end
  end
  if s.charge <= 0 then endSpin( s, t, false ) end
end

local function runKeys( s, t )
  local w, m = ability_Branson_W_Shields, modifier_Branson_Passive
  if s.w.down and not s.w.used and t - s.w.since >= w.tap + 0.05 and s.spin == nil and not s.pulling and not s.throwing and not m.Stunned( s.id ) and not m.Silenced( s.id ) then
    s.w.used = true
    startBulwark( s, t )
  end
  -- a tap swaps at once; while a shield is away the swap waits and comes the moment it is back
  if s.swap and s.shield == nil and s.spin == nil and not s.throwing and s.bulwark == nil then
    s.swap = nil
    s.held = 3 - s.held
    show( s, "branson_swap_" .. m.colours[ s.held ], nil, s.id )
  end
  if s.bulwark ~= nil then tauntNear( s, t ) end
  if s.bulwark ~= nil and ( t >= s.bulwark.ends or m.Stunned( s.id ) ) then endBulwark( s ) end
end

-- ---- the keys: every press of W or R turns "down" into "up" and back; the launcher sends the one when the key comes up ----
-- After this many seconds the key counts as up by itself, and the launcher (heldkeys.go, heldKeysMost) doesn't tell it came
-- up: so if a press ever gets lost, down and up are right again by then
M.holds = { w = 3.5, r = 9 }

-- The better way, when the match runs on the player's own PC: the launcher counts the taps itself and writes them into keys.lua, which the
-- match runs 20 times a second (heldkeys_direct.go; it calls M.Told). The game can lose a press, the file can't. The game's own
-- press only proves that the key was meant for the game and not for the chat.
local function direct( s, t ) return s.keys ~= nil and t - s.keys.at < 3 end
local function settle( s, t )
  local key, k = s.w, s.keys
  local meant = t - ( key.heardAt or -9 )
  if t - k.owedAt > 0.5 then k.owed = 0 end                                          -- typed in the chat
  if k.owed > 0 then
    if meant < 0.5 and s.bulwark == nil then
      if k.owed % 2 == 1 then s.swap = not s.swap end
      k.owed = 0
      runKeys( s, t )
    end
  end
  if k.hold and not key.down and not k.held and meant < 1.2 then
    k.held, key.down, key.used, key.since = true, true, false, t - 1                -- runKeys starts Bulwark
    runKeys( s, t )
  elseif not k.hold and k.held then
    k.held, key.down = false, false
    if s.bulwark ~= nil then endBulwark( s ) end
  end
  if k.letR and t >= k.letR then
    k.letR, s.r.down = nil, false
    if s.spin ~= nil and s.spin.ending == nil then endSpin( s, t, true ) end
  end
end
-- Q: the game's press says it was meant for the game, the file says that the key is really down (letting go is a press too)
local function settleQ( s, t )
  local key, k = s.q, s.keys
  if key.open and t - key.heardAt > 0.4 then key.open, key.spot = nil, nil end
  if key.open and t - ( k.qdAt or -9 ) < 0.4 then
    k.qdAt = nil
    key.open = nil
    if startTwirl( s, t ) and key.spot ~= nil and k.qu >= k.qd then      -- a short tap: already up again. Else that press was an older one's end
      modifier_Branson_Passive.Fling( s, key.spot ) end
    key.spot = nil
  end
  if s.twirl ~= nil and k.qu >= k.qd then                -- it is up: the press with the cursor comes any moment
    s.twirl.up = s.twirl.up or t
    local x = s.twirl
    if x.spot ~= nil and t - x.spotAt < 0.4 then modifier_Branson_Passive.Fling( s, x.spot )
    elseif t - x.up > 0.3 then modifier_Branson_Passive.Fling( s, nil ) end
  end
end
M.KeyQ = function( s, abilityRank, spot )
  if modifier_Branson_Passive.JustLearned( s, ability_Branson_Q_Slam.me ) then return end
  local key, t = s.q, now()
  key.rank = abilityRank
  local x = s.twirl
  if x ~= nil then
    if direct( s, t ) and s.keys.qu < s.keys.qd and t - x.since < ability_Branson_Q_Slam.hold - 0.2 then
      x.spot, x.spotAt = spot, t                           -- the file still says down: thrown when it says up; an older press that came late throws nothing
      return
    end
    return M.Fling( s, spot )
  end
  if t < ( key.deaf or 0 ) then return end
  if not direct( s, t ) then return startTwirl( s, t ) end
  if key.open and t - key.heardAt <= 0.4 then key.spot = spot else key.open, key.heardAt, key.spot = true, t, nil end
  settleQ( s, t )
end
-- id: whose keys; n goes up with every word; taps: W taps so far; hold: W is being held; ups: how often R came up; qd, qu: how often Q went down and came up
-- who is a Branson here, for the launcher (keys.lua returns it into the match's log until the launcher knows, heldkeys_match.go)
M.Here = function()
  local t, words = now(), {}
  if t - ( branson_said or -9 ) < 1 then return end
  branson_said = t
  for _, s in pairs( branson ) do
    if type( s ) == "table" and s.id ~= nil and nObjectManager.IsValidObject( s.id ) then
      local player = nPlayer.GetPlayerIdForObject( s.id )
      if player ~= nil then words[ #words + 1 ] = "[branson_keys_here_" .. tostring( branson_token ) .. "_" .. tostring( player ) .. "_" .. tostring( s.id ) .. "]" end
    end
  end
  if #words > 0 then return table.concat( words, " " ) end
end
M.Told = function( id, n, taps, hold, ups, qd, qu )
  local s, t = branson[ id ], now()
  if s == nil or s.p == nil then return end
  local k = s.keys
  qd, qu = qd or 0, qu or 0
  if k == nil or n < k.n then
    s.keys = { n = n, at = -9, taps = taps, ups = ups, owed = 0, owedAt = t, hold = false, qd = qd, qu = qu }   -- only what comes from now on counts
    return
  end
  if n ~= k.n then
    if not direct( s, t ) then s.w.down, s.r.down = false, false end
    if taps > k.taps then k.owed, k.owedAt = k.owed + taps - k.taps, t end
    if qd > k.qd then k.qdAt = t end
    k.qd, k.qu = qd, qu
    if ups > k.ups then k.letR, k.upAt = t, t end
    k.n, k.at, k.taps, k.ups, k.hold = n, t, taps, ups, hold
  end
  if direct( s, t ) and alive( s.id ) then settle( s, t ) settleQ( s, t ) end
end
M.Key = function( s, name, abilityRank )
  local t, key, m = now(), s[ name ], modifier_Branson_Passive
  if name == "w" and nAbility.GetCooldownRemaining( s.id, ability_Branson_W_Shields.me ) > 0 then key.down = false return end   -- after a hold: no swap either
  key.rank, key.heard, key.heardAt = abilityRank, ( key.heard or 0 ) + 1, t
  if direct( s, t ) then
    if name == "w" then return settle( s, t ) end
    if s.spin ~= nil then return end
    key.down = false                                                                -- each press of R is a new one
    if t - ( s.keys.upAt or -9 ) < 0.4 then s.keys.letR = t + 0.1 end                 -- a short press: it came up before the match heard of it
  end
  if not key.down or t - key.since > m.holds[ name ] then
    key.down, key.since, key.used = true, t, false
    if name == "r" and s.spin == nil and s.charge >= ability_Branson_R_Spin.needs and alive( s.id ) and not m.Stunned( s.id ) and not m.Silenced( s.id ) and not s.pulling then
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
  elseif not key.used and t - key.since < 0.6 and alive( s.id ) then              -- a tap: every one counts (runKeys)
    s.swap = not s.swap
    runKeys( s, t )
  end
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
    if s.bulwark ~= nil then counts = counts * ability_Branson_W_Shields.charges end
    s.charge = math.min( m.most, s.charge + counts * much / ( m.healthPerCharge * nGameObject.GetMaxHitPoints( s.id ) ) )
  end
  if s.bulwark ~= nil then
    local w = ability_Branson_W_Shields
    local stopped = much * ( nAbility.GetRankedValue( w.block, s.bulwark.rank ) + w.blockCharged * s.charge / m.most )
    s.bulwark.blocked = s.bulwark.blocked + stopped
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
  local part, most = s.charge / m.most, math.max( 1, nGameObject.GetMaxHitPoints( s.id ) )
  setStat( s, "haste", "Haste", math.floor( part * m.HasteAt( s.id ) ) )
  local missing = alive( s.id ) and math.max( 0, 1 - nGameObject.GetHitPoints( s.id ) / most ) or 0
  setStat( s, "regen", "HealthRegen", math.floor( m.regen * most * missing * part + 0.5 ) )   -- the game counts it per 5 seconds
  setStat( s, "slower", "MovementSpeedPercentDecrease", s.spin ~= nil and ability_Branson_R_Spin.slow or 0 )
  setStat( s, "noAttack", "AutoAttackDisabled", ( s.bulwark ~= nil or s.spin ~= nil or s.twirl ~= nil ) and 1 or 0 )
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
  local arm, aura = {}, {}
  s.motes, s.moteFx = s.motes or {}, s.moteFx or {}
  for kind = 1, 2 do
    arm[ kind ] = s.spin == nil and not ( s.shield ~= nil and s.shield.kind == kind )
    aura[ kind ] = s.spin ~= nil or arm[ kind ] and s.held == kind         -- in R they are out on the chains
    word = word .. tostring( arm[ kind ] ) .. tostring( aura[ kind ] )
    local motes = s.spin ~= nil and alive( s.id ) and "branson_motes_far_" .. m.colours[ kind ] or nil     -- only in R. On his arm they trailed behind him [M: out]
    if s.motes[ kind ] ~= motes then                                       -- the particles around it
      if s.moteFx[ kind ] ~= nil then nEffect.DestroyEffect( s.id, false, s.moteFx[ kind ] ) end
      s.motes[ kind ], s.moteFx[ kind ] = motes, motes and keepShowing( s, motes, s.id ) or nil
    end
  end
  if word == s.wornAs and t - ( s.wornAt or 0 ) < 3 then return end   -- again now and then: his game may still have been loading
  s.wornAs, s.wornAt = word, t
  for kind = 1, 2 do
    nGameObject.SetMaterialOnOrOff( s.id, m.arms[ kind ], arm[ kind ] )
    nGameObject.SetMaterialOnOrOff( s.id, m.auras[ kind ], aura[ kind ] )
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
  local want = s.spin ~= nil and s.spin.ending == nil and "spin" or s.twirl ~= nil and 10 + s.held or s.held
  if s.stands == want then return end
  s.stands = want
  if want == "spin" then
    for _, one in ipairs( { "Idle", "Move", "MoveStop" } ) do nGameObject.SetOverrideAnimationState( s.id, index[ one ], m.spinning ) end
    return
  end
  if s.twirl ~= nil then
    nGameObject.SetOverrideAnimationState( s.id, index.Idle, m.twirls[ s.held ] )
    nGameObject.SetOverrideAnimationState( s.id, index.Move, m.twirls[ s.held ] )
    nGameObject.SetOverrideAnimationState( s.id, index.MoveStop, m.twirls[ s.held ] )
    return
  end
  nGameObject.SetOverrideAnimationState( s.id, index.Idle, m.stands[ s.held ] )
  nGameObject.SetOverrideAnimationState( s.id, index.Move, m.runs[ s.held ] )
  nGameObject.SetOverrideAnimationState( s.id, index.MoveStop, m.stops[ s.held ] )
end
M.Tidy = function( s )
  s.stands = nil                                          -- set again when he is back
  wipeShield( s ) endBulwark( s ) dropSpin( s ) endTwirl( s )
  s.w.down, s.r.down, s.throwing, s.pulling, s.toHeal, s.swap = false, false, nil, nil, nil, nil
end

-- while the shield is out there the Q slot holds "pull it back" (one press, no aiming)
local function slotQ( s )
  local back = s.shield ~= nil and s.shield.phase ~= "back" and nGameObject.IsAlive( s.id )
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
    .. ( s.twirl == nil and "-" or t - s.twirl.since < ability_Branson_Q_Slam.grow and "g" or "f" )      -- Q's circle: grows, full
  if branson_file ~= nil and t - branson_file < 1 then word = word .. "k" .. branson_token .. "_" .. tostring( s.id ) end   -- keys.lua is running here; his number is another one on the player's screen
  if word == s.told and t - s.toldAt < 3 then return end      -- again now and then: his game may still have been loading
  local screen = nModifier.GetFirstModifierByGUID( s.id, m.screen )
  if screen == nil or screen == kObjIDNone then return end
  s.told, s.toldAt = word, t
  nAbility.SendMessageToClientAbility( screen, { eventID = "b_" .. word, forcefieldObject = s.id,
    forcefieldLocation = s.shield ~= nil and s.shield.pos or nGameObject.GetPosition( s.id ) } )
end

M.Step = function( s, t )
  local living = nGameObject.IsAlive( s.id )
  if s.alive and not living then
    s.charge = s.charge * modifier_Branson_Passive.deathKeeps
    modifier_Branson_Passive.Tidy( s )
  end
  s.alive = living
  modifier_Branson_Passive.Ranks( s, t )
  if living then
    if direct( s, t ) then settle( s, t ) settleQ( s, t ) end
    runKeys( s, t )
    runTwirl( s, t )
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
