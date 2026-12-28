if now>=T.at and S[T.step] then
  local fine,r=pcall(S[T.step]) if not fine then p('STEP %d ERROR %s',T.step,tostring(r)) r=1 end
  T.step=T.step+1 T.at=now+(r or 0.1)
  if S[T.step]==nil then p('ALLDONE') end
end
return table.concat(out,'\n')
