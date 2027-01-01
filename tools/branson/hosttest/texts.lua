-- every ~token~ in the ability texts is answered with a number, at the first and the last rank
S[1]=function()
  for _,x in ipairs({
    {ability_Branson_Q_Slam,5,{'damage','addDamage','charge'}},
    {ability_Branson_E_Pull,5,{'damage','addDamage','slow','slowLong','charge','slowFull'}},
    {ability_Branson_W_Shields,5,{'taunt','block','longer','more'}},
    {ability_Branson_R_Spin,3,{'needs','longest','healsFull','spin','addSpin','shred','blastAll','addBlast'}},
    {modifier_Branson_Passive,1,{'haste','basic'}}}) do
    for _,r in ipairs(x[2]>1 and {1,x[2]} or {1}) do
      local line,good={},true
      for _,k in ipairs(x[3]) do
        local q={myObjectID=T.b,rank=r,token=k}
        x[1][nAbilityFns.TranslateToken](q)
        if type(q.translatedToken)~='number' then good=false end
        line[#line+1]=k..'='..tostring(q.translatedToken)
      end
      ok(good,'rank %d: %s',r,table.concat(line,' '))
    end
  end
end
