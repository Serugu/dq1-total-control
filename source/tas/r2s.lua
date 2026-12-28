dofile(os.getenv("LUADIR").."/../tas/tas.lua")
main(function() local T=tonumber(os.getenv("T"),16) open("r2_6") waitIdle() takeStone() local s=snap() local t0=os.time() local n,m=0,0 local w=tonumber(os.getenv("W0"))
  while os.time()-t0<tonumber(os.getenv("SECS") or "50") do restore(s) watch=false win=nil ramx=nil wait(w) yes() pick(8,0,T) for i=1,110 do wait(1) if ramx then wait(8) break end end n=n+1 if ramx then m=m+1 end
    if win then P("★ w%d T%02X sp%02X %s",w,T,win.sp,win.a) end w=w+1 end P("終わり %d件 RAM実行 %d 最後 w%d",n,m,w-1) end)
