-- 書き換えなしで入力だけを記録する道具。emu.write は使わない
local U=os.getenv local DIR=U("LUADIR").."/../tas/" dofile(DIR.."routes.lua")
R=function(a) return emu.read(a,emu.memType.nesInternalRam) end
out=io.open(U("OUT")..".txt","w") function P(...) out:write(string.format(...),"\n") out:flush() end
local BN={"right","left","down","up","start","select","b","a"} local BV={right=128,left=64,down=32,up=16,start=8,select=4,b=2,a=1}
pad=0 pn=0 log={} resets={} frame=0
local function set(v) local t={} for k,x in pairs(BV) do t[k]=v&x~=0 end emu.setInput(t,0,0) end
emu.addEventCallback(function() pn=pn+1 log[pn]=pad set(pad) end,emu.eventType.inputPolled)
function hook(a,f) emu.addMemoryCallback(f,emu.callbackType.exec,a,a,emu.cpuType.nes) end
function shot(n) local f=io.open(U("OUT").."_"..n..".png","wb") f:write(emu.takeScreenshot()) f:close() end
function dump(a,n) local t={} for i=0,n-1 do t[#t+1]=string.format("%02X",R(a+i)) end return table.concat(t," ") end
local co function main(fn) co=coroutine.create(fn) end
function finish(c) out:close() emu.stop(c) end
emu.addEventCallback(function() frame=frame+1 if co then local ok,e=coroutine.resume(co) if not ok then P("ERR %s",tostring(e)) finish(3) elseif coroutine.status(co)=="dead" then finish(0) end end end,emu.eventType.startFrame)
function wait(n) for _=1,n do coroutine.yield() end end
local req,got,ldr,ld
local function svc() if ldr then local s=ldr ldr=nil emu.loadSavestate(s.d) pn=s.n ld=true elseif req then req=false got={d=emu.createSavestate(),n=pn} end end
hook(0xAB18,svc)
function snap() got=nil req=true while not got do wait(1) end return got end
function restore(s) pad=0 ld=false ldr=s local g=0 while not ld do wait(1) g=g+1 if g==12 then emu.reset() end if g>200 then error("戻れない") end end end
function press(b,h,g) pad=BV[b] wait(h or 2) pad=0 wait(g or 4) end
local idleAt=-9 hook(0xC905,function() idleAt=frame end) function idle() return frame-idleAt<=1 end
function waitIdle(m) local g=0 local c=0 while c<4 and g<(m or 900) do wait(1) g=g+1 c=idle() and c+1 or 0 end return c>=4 end
nch=0 hook(0xC61D,function() nch=nch+1 chAt=frame end)
fight=false hook(tonumber(U("BATTLE"),16),function() fight=true end)
function waitch(m) local g=0 while nch<1 and g<(m or 400) do wait(1) g=g+1 end wait(3) return nch>=1 end
function row(r) local g=0 while R(0xD9)~=r and g<60 do press(R(0xD9)<r and "down" or "up",2,5) g=g+1 end if R(0xD9)~=r then error("行 "..r) end end
function col(c) local g=0 while R(0xD8)~=c and g<20 do press(c==1 and "right" or "left",2,5) g=g+1 end if R(0xD8)~=c then error("列 "..c) end end
function menu(c,r) waitIdle() nch=0 local g=0 while nch<1 and g<30 do press("a",3,20) g=g+1 end waitch() col(c) row(r) nch=0 press("a",2,2) end
-- 会話を最後まで送る。選択窓が出たら「いいえ」
function talk(m) local g=0 local c=0 while g<(m or 400) do g=g+1
    if nch>0 then wait(3) row(1) nch=0 press("a",2,6) c=0 end
    for i=1,10 do wait(1) c=idle() and c+1 or 0 end if c>=8 then return true end
    if nch==0 and not idle() then press("a",2,3) end end error("会話が終わらない") end
local DX={right={1,0},left={-1,0},down={0,1},up={0,-1}}
function DX_(d,i) return DX[d][i] end
retries=0
function step(d,exit) waitIdle() local s=snap() local x,y,m=R(0x3A),R(0x3B),R(0x45) local k=0
  while true do if k>0 then restore(s) wait(k) retries=retries+1 end fight=false
    local sx,sy=R(0x90),R(0x92) pad=BV[d] local g=0 while g<34 and R(0x90)==sx and R(0x92)==sy and R(0x45)==m do wait(1) g=g+1 end pad=0
    g=0 while g<700 and not fight do wait(1) g=g+1 if idle() and (R(0x3A)~=x or R(0x3B)~=y or R(0x45)~=m or g>40) then break end end
    if not fight and (R(0x45)~=m or R(0x3A)==x+DX[d][1] and R(0x3B)==y+DX[d][2]) then return true end
    if not fight and R(0x3A)==x and R(0x3B)==y and R(0x45)==m then blk=(blk or 0)+1 if blk%60==0 then P('ふさがれている %d回 (%d,%d)',blk,x,y) end if blk>600 then error('どかない') end wait(17) waitIdle() s=snap() k=-1 end
    if not fight and (R(0x3A)~=x or R(0x3B)~=y) and not exit then P("2歩 %d,%d→%d,%d",x,y,R(0x3A),R(0x3B)) end
    k=k+1 if k>120 then error(string.format("進めない map%02X %d,%d %s 戦闘%s",m,x,y,d,tostring(fight))) end end end
opened={}
function go(name) for d in ROUTE[name]:gmatch("%a+") do local k=string.format("%d,%d,%d",R(0x45),R(0x3A)+DX[d][1],R(0x3B)+DX[d][2])
    if DOOR[k] and not opened[k] and R(0x45)~=5 then opened[k]=true local q=R(0xBF) menu(0,3) talk() P("扉 %s 鍵 %d→%d",k,q,R(0xBF)) end step(d) end
  P("%s 到着 map%02X (%d,%d) HP%d MP%d poll %d やり直し %d",name,R(0x45),R(0x3A),R(0x3B),R(0xC5),R(0xC6),pn,retries) end
function stairs() local m=R(0x45) menu(0,2) local g=0 while R(0x45)==m and g<300 do wait(1) g=g+1 end if R(0x45)==m then error("階段") end waitIdle() end
function chest() local n0=dump(0x2A,10) menu(1,3) wait(20) talk() P("宝箱 記録 %s G%d 薬草%d 持ち物 %s",dump(0x2A,16),R(0xBC)+256*R(0xBD),R(0xC0),dump(0xC1,4)) end
function save(n) local s=snap() local f=io.open(DIR..n..".mss","wb") f:write(s.d) f:close() f=io.open(DIR..n..".log","wb") local t={} for i=1,s.n do t[i]=string.char(log[i]) end f:write(table.concat(t)) f:close()
  f=io.open(DIR..n..".rst","w") for _,v in ipairs(resets) do f:write(v,"\n") end f:close() P("保存 %s poll %d",n,s.n) end
function open(n) local f=io.open(DIR..n..".mss","rb") local d=f:read("a") f:close() f=io.open(DIR..n..".log","rb") local l=f:read("a") f:close() log={} for i=1,#l do log[i]=l:byte(i) end resets={} for v in io.lines(DIR..n..".rst") do resets[#resets+1]=tonumber(v) end wait(5) local keep=log ldr={d=d,n=#l} ld=false while not ld do wait(1) end for i=1,#l do log[i]=l:byte(i) end end
-- じゅもん
local LIST="0 1 2 3 4 30 31 32 33 34 5 6 7 8 9 44 45 46 47 48 10 11 12 13 14 49 50 51 52 53 15 16 17 18 19 54 55 56 57 58 20 21 22 23 24 38 39 40 41 42 25 26 27 28 29 59 60 61 62 63 35 36 37 43"
local pos,i={},0 for v in LIST:gmatch("%d+") do pos[tonumber(v)]=i i=i+1 end
function jumon(pw) wait(150) press("start",3,40) press("down",3,20) press("right",3,20) press("start",3,160) local n=0
  for v in pw:gmatch("%d+") do n=n+1 v=tonumber(v) local p=pos[v] local tx,ty=7+2*(p%10),0xD+2*(p//10) local g=0
    while (R(0x8E)~=tx or R(0x8F)~=ty) and g<80 do g=g+1 press(R(0x8F)<ty and "down" or R(0x8F)>ty and "up" or R(0x8E)<tx and "right" or "left",2,2) end if g>=80 then error("カーソル "..n) end press("a",2,4) end
  wait(60) idleAt=-9 local g=0 while not idle() and g<300 do press("a",3,9) g=g+1 end waitIdle() P("開始 %s poll %d",dump(0xB5,19),pn) end
-- 全滅するまで戦う。act: 0=たたかう / 4=じゅもん一覧の行(マホトーン)
function dieHere(d1,d2,act) local n=0 local t=0
  while R(0x45)~=5 do t=t+1 if t>60 then error("全滅できない") end
    if not fight then fight=false waitIdle(200) local g=0 while not fight and g<400 do pad=BV[(g//40)%2==0 and d1 or d2] wait(1) g=g+1 end pad=0 if fight then n=n+1 P("戦闘%d 敵%02X HP%d poll %d",n,R(0xE0),R(0xC5),pn) end end
    if fight then nch=0 local g=0 while g<900 do g=g+1 wait(4)
        if R(0x45)==5 then break end
        if idle() then local c=0 for i=1,6 do wait(1) c=idle() and c+1 or 0 end if c>=5 then break end end
        if nch>0 then wait(3) nch=0 if act==0 then row(0) press("a",2,4) else col(1) row(0) press("a",2,4) waitch(120) row(act) nch=0 press("a",2,4) end
        elseif not idle() then press("a",2,2) end end fight=false end end
  P("全滅 poll %d",pn) nch=0 talk() P("復活 map%02X (%d,%d) HP%d MP%d G%d 記録 %s",R(0x45),R(0x3A),R(0x3B),R(0xC5),R(0xC6),R(0xBC)+256*R(0xBD),dump(0x28,18)) end
-- 乱数の順番
local idx,ord={},{} do local lo,hi=0,0 for n=0,32767 do idx[hi*256+lo]=n ord[n]={lo,hi} local s=((hi*256+lo)*3)&0xFFFF lo=s&255 hi=((s>>8)+lo)&255 lo=lo+0x81 hi=(hi+(lo>>8))&255 lo=lo&255 end end
function ridx() return idx[R(0x95)*256+R(0x94)] end ORD=ord
att=nil hook(0xC377,function() if watch and not att then att={ridx(),R(0x4F),R(0x94),R(0x95)} end end)
fills=0 hook(0xBF00,function() local p=R(0x42)+R(0x43)*256 if watch and p<0x2000 and p&0x7FF>=0x100 and p&0x7FF<0x200 then fills=fills+1 end end)
function takeStone() menu(1,3) wait(10) local g=0 while nch<1 and g<60 do wait(16) if nch<1 then press("a",2,3) end g=g+1 end waitch() P("はい/いいえ poll %d",pn) end
function yes() row(0) nch=0 press("a",2,2) waitch() end
function pick(r,d,T) wait(d) row(r-1) press("down",2,2) local g=0 while R(0x4F)~=T and g<300 do wait(1) g=g+1 end if g>=300 then error("4F") end watch=true att=nil fills=0 pad=1 wait(3) pad=0 end
function chestGold(ok) waitIdle() local s=snap() for k=0,200 do if k>0 then restore(s) wait(k) end chest() local g=R(0xBC)+256*R(0xBD) if ok(g) and R(0xDF)&0x40==0 then P("お金 %d (試し %d回目) flags %02X",g,k+1,R(0xDF)) return end end error("お金が合わない") end
function heal(target) waitIdle() local s=snap() for k=0,120 do if k>0 then restore(s) wait(k) end menu(1,0) waitch() row(0) nch=0 press("a",2,3) talk() if R(0xC5)==target then P("ホイミ HP%d MP%d (試し %d回目)",R(0xC5),R(0xC6),k+1) return end end error("HPが合わない") end
win=nil hook(0x00BC,function() if watch and not win then win={sp=emu.getState()["cpu.sp"],a=dump(0x98,29),pn=pn} end end)
ramx=nil emu.addMemoryCallback(function(a) if watch and not ramx then ramx=string.format("%04X",a) end end,emu.callbackType.exec,0,0x1FFF,emu.cpuType.nes)
