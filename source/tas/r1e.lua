dofile(os.getenv("LUADIR").."/../tas/tas.lua")
main(function() open("r1_5") waitIdle() takeStone() yes() row(8) P("持ち物窓 9E=%02X %s",R(0x9E),dump(0xA3,12)) local s=snap() wait(2) local i0=ridx()
  pick(8,0,0xD8) local g=0 while not att and g<60 do wait(1) g=g+1 end local K=(att[1]-i0)%32768 P("較正 K=%d 4F=%02X",K,att[2])
  local d=0 while ORD[(i0+K+d)%32768][2]~=0xF7 or ORD[(i0+K+d)%32768][1]>=0x6D or ORD[(i0+K+d)%32768][1]==0x57 do d=d+1 end
  restore(s) wait(2) P("乱数位置の差 %d",(ridx()-i0)%32768) pick(8,d,0xD8) wait(200) P("待ち %d 乱数 %02X %02X 4F=%02X 書き込み %d",d,att[3],att[4],att[2],fills) P("stack %s",dump(0x140,16)) P("stack %s",dump(0x181,64)) shot("wipe")
  -- リセット
  resets[#resets+1]=pn emu.reset() wait(20) P("リセット後 %s | %s",dump(0,4),dump(0x181,16)) save("r1_6") end)
