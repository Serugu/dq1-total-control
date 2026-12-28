dofile(os.getenv("LUADIR").."/../tas/tas.lua")
local function hex(s) local t={} for v in s:gmatch("%x%x") do t[#t+1]=tonumber(v,16) end return t end
local S1,S2=hex(os.getenv("S1")),hex(os.getenv("S2")) local w,T,NM=tonumber(os.getenv("W0")),tonumber(os.getenv("T"),16),os.getenv("NM")
local st1,st2,cnt=nil,nil,0 hook(0x18C8,function() if watch and not st1 then st1=pn end end) hook(0x0510,function() if watch and not st2 then st2=pn end end) hook(0x18D3,function() if watch then cnt=cnt+1 end end)
main(function() open("r2_6") waitIdle() takeStone() local s=snap() restore(s) wait(w) yes() pick(8,0,T) for i=1,110 do wait(1) if win then break end end
  if not win then P("届かず") return end P("ローダー開始 poll %d sp%02X",win.pn,win.sp) wait(4) shot("0")
  local top=(0x11+win.sp-1)&0xFF local m={} for a=0xC8,top do local v=R(a) m[a]=(a>=0xE6 and v~=0) and v or 1 end for i,v in ipairs(S1) do m[0xC7+i]=v end m[0xC7]=0x18 m[0xC6]=0xC8 local bad=0
  for a=top,0xC7,-1 do pad=m[a] wait(2) pad=0 wait(3) if R(a)~=m[a] and a<0xE6 then bad=bad+1 end end P("1段目 ずれ %d  %s",bad,dump(0xC5,26)) if bad>0 then return end
  pad=m[0xC6] for i=1,20 do wait(1) if st1 then break end end P("1段目 開始 %s",tostring(st1))
  for i,v in ipairs(S2) do pad=v local g=0 while cnt<i and g<10 do wait(1) g=g+1 end if g>=10 then P("止まった %d",i) return end end pad=0
  local ok=0 for i,v in ipairs(S2) do if R(0x50F+i)==v then ok=ok+1 end end P("2段目 %d/%d 開始 %s poll %d",ok,#S2,tostring(st2),pn) wait(40) shot("1") 
  local L=pn local f=io.open(os.getenv("LUADIR").."/../tas/"..NM..".log","wb") local t={} for i=1,L do t[i]=string.char(log[i]) end f:write(table.concat(t)) f:close() f=io.open(os.getenv("LUADIR").."/../tas/"..NM..".rst","w") for _,v in ipairs(resets) do f:write(v,"\n") end f:close() P("入力データ %s %d フレーム リセット %s",NM,L,table.concat(resets,",")) end)
