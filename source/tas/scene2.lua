dofile(os.getenv("LUADIR").."/../tas/tas.lua")
local function hex(s) local t={} for v in s:gmatch("%x%x") do t[#t+1]=tonumber(v,16) end return t end
local S1,S2=hex(os.getenv("S1")),hex(os.getenv("S2")) local w,T,NM=tonumber(os.getenv("W0")),tonumber(os.getenv("T"),16),os.getenv("NM")
local st1,st2,cnt=nil,nil,0 local gc=0 hook(tonumber(os.getenv('GOT'),16),function() if watch then gc=gc+1 end end) hook(0x18C8,function() if watch and not st1 then st1=pn end end) hook(0x0710,function() if watch and not st2 then st2=pn end end) hook(0x18D3,function() if watch then cnt=cnt+1 end end)
local CAP=os.getenv("CAP") local capn,capon=0,false local ap=nil
if CAP then local function rec(v) if capon then ap:write('B ',pn,' ',v,'\n') end end
  for _,a in ipairs{0x00C1,0x18C1} do hook(a,function() rec(emu.getState()['cpu.a']) end) end hook(0x18D3,function() rec(emu.getState()['cpu.a']) end)
  hook(tonumber(os.getenv('GOT'),16),function() local s=emu.getState() if not(s['cpu.a']==0 and R(0x100+((s['cpu.sp']+1)&255))==0x17) then rec(s['cpu.a']) end end)
  ap=io.open(CAP.."/apu.txt","w") local apf=function(a,v) if capon then ap:write(emu.getState()["cpu.cycleCount"]," ",string.format("%X %d\n",a,v)) end end
  emu.addMemoryCallback(apf,emu.callbackType.write,0x4000,0x4013,emu.cpuType.nes) emu.addMemoryCallback(apf,emu.callbackType.write,0x4015,0x4015,emu.cpuType.nes) emu.addMemoryCallback(apf,emu.callbackType.write,0x4017,0x4017,emu.cpuType.nes)
  emu.addEventCallback(function() if capon then local f=io.open(string.format("%s/f%05d.png",CAP,capn),"wb") f:write(emu.takeScreenshot()) f:close() ap:write("F ",capn," ",emu.getState()["cpu.cycleCount"]," ",pn," ",log[pn] or 0,"\n") capn=capn+1 end end,emu.eventType.endFrame) end
main(function() open("r2_6") waitIdle() takeStone() local s=snap() restore(s) wait(w) yes() if CAP then local w0=pn end pick(8,0,T) capon=CAP~=nil for i=1,110 do wait(1) if win then break end end
  if not win then P("届かず") return end P("ローダー開始 poll %d sp%02X",win.pn,win.sp) wait(4) shot("0")
  local top=(0x11+win.sp-1)&0xFF local m={} for a=0xC8,top do local v=R(a) m[a]=(a>=0xE6 and v~=0) and v or 1 end for i,v in ipairs(S1) do m[0xC7+i]=v end m[0xC7]=0x18 m[0xC6]=0xC8 local bad=0
  for a=top,0xC7,-1 do pad=m[a] wait(2) pad=0 wait(3) if R(a)~=m[a] and a<0xE6 then bad=bad+1 end end P("1段目 ずれ %d  %s",bad,dump(0xC5,26)) if bad>0 then return end
  pad=m[0xC6] for i=1,20 do wait(1) if st1 then break end end P("1段目 開始 %s",tostring(st1))
  for i,v in ipairs(S2) do pad=v local g=0 while cnt<i and g<10 do wait(1) g=g+1 end if g>=10 then P("止まった %d",i) return end end pad=0
  local ok=0 for i,v in ipairs(S2) do if R(0x70F+i)==v then ok=ok+1 end end P("2段目 %d/%d 開始 %s poll %d",ok,#S2,tostring(st2),pn)
  local f=io.open(os.getenv("OUTD").."scene.bin","rb") local q=f:read("a") f:close() local ev={} for l in io.lines(os.getenv("OUTD").."scene.ev") do local a,b=l:match("^(%d+)\t(.*)") ev[#ev+1]={tonumber(a),b} end
  local GM={} do local f=io.open(os.getenv("OUTD").."scene.gm","r") if f then for l in f:lines() do local a,h=l:match("^(%d+) (%x+)") if a then local x={} for v in h:gmatch("%x%x") do x[#x+1]=tonumber(v,16) end GM[tonumber(a)]=x end end f:close() end end
  local jc=0 hook(tonumber(os.getenv("JOYAT") or "0406",16),function() jc=jc+1 end)
  local e=1 local ef=io.open(os.getenv("OUT")..".ev","w") local function marks(i) while ev[e] and ev[e][1]<=i do ef:write(pn,"\t",ev[e][2],"\n") if ev[e][2]:sub(1,3)=="OFF" or ev[e][2]:sub(1,3)=="ACT" then shot(string.format("m%02d",e)) end e=e+1 end end
  gc=0 for i=1,#q do marks(i-1) pad=q:byte(i) local g=0 while gc<i and g<900 do wait(1) g=g+1 end if g>=900 then P("劇が止まった %d/%d pc%04X",i,#q,emu.getState()["cpu.pc"]) shot("stop") ef:close() return end
    if GM[i] then marks(i-1) if ev[e] and ev[e][2]:find('^ACT') then ef:write(pn,'\t',ev[e][2],'\n') e=e+1 end jc=0 local x=GM[i] for k=1,#x do pad=x[k] local g=0 while jc<k and g<30 do wait(1) g=g+1 end if g>=30 then P("弾幕が止まった %d/%d pc%04X",k,#x,emu.getState()["cpu.pc"]) shot("stop") return end if k==2 or k==60 then P('k%d OAM %s | %s  03=%02X 05=%02X',k,dump(0x200,24),dump(0x258,16),R(3),R(5)) end if k%90==45 then shot(string.format("g%05d",i*10+k//90)) end end pad=0 P("弾幕 終わり HIT %d 位置 %02X %02X poll %d",R(0x28),R(0x20),R(0x21),pn) end end pad=0 marks(#q) ef:close() P("劇 終わり poll %d",pn) wait(30) shot("last") capon=false if ap then ap:close() end
  local L=pn local f=io.open(os.getenv("LUADIR").."/../tas/"..NM..".log","wb") local t={} for i=1,L do t[i]=string.char(log[i]) end f:write(table.concat(t)) f:close() f=io.open(os.getenv("LUADIR").."/../tas/"..NM..".rst","w") for _,v in ipairs(resets) do f:write(v,"\n") end f:close() P("入力データ %s %d フレーム リセット %s",NM,L,table.concat(resets,",")) end)
