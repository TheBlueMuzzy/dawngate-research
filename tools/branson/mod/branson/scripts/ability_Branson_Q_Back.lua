-- Branson Q while his shield is planted: one press pulls it back, no aiming. It sits in the Q slot only that long
-- (modifier_Branson_Passive swaps it in and out, the way Dancer's stances swap hers).
require( "Abilities!ability_Branson_Q_Slam.lua" )
ability_Branson_Q_Back = nAbility.create()
local B = ability_Branson_Q_Back
B.cooldown = { 0 }
B.interfaceType = nAbilityInterfaceType.SelfCast
B.castType = nAbilityCastType.Self
B.castOnTopFlags = nCastOnTopFlags.CastOnTop
B.cooldownType = nCooldownType.Manual
B.descriptors = nDescriptors.DoesNotGenerateAbilityUsedCallback
B.hasteCoefficient = 0
B.requiresAgent = false
B.allowsMovement = true
B.faceTargetOnCreate = false
B.icon = "Heroes/Sculptor/branson/icons/branson_q_back.dds"
B.localizedGroup = nUtil.SPID( "branson" )
B.localizedName = nUtil.ToGUID( "0x4d5b0014" )
B.localizedDescription = nUtil.ToGUID( "0x4d5b0015" )
B.localizedShortDescription = nUtil.ToGUID( "0x4d5b0016" )
B.me = nUtil.SPID( "ability_Branson_Q_Back" )
nAbility.RegisterAbility( "ability_Branson_Q_Back" )

B[ nAbilityFns.Tick ] = function( p )
  local m = modifier_Branson_Passive
  local s = m.State( p.myObjectID )
  local x = s.shield
  if s.bulwark ~= nil or s.spin ~= nil or x == nil or x.phase ~= "planted" then return false end
  local wait = ability_Branson_Q_Slam.recastAfter - ( nGameSimulator.GetGameTime() - x.at )
  if wait > 0 then nThread.WaitForXSeconds( wait, kObjIDNone ) end       -- pressed a moment too early: as soon as it can
  if s.shield == x and x.phase == "planted" and s.bulwark == nil and s.spin == nil then m.Recall( s, true ) end
end
