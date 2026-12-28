dofile(os.getenv("LUADIR").."/../tas/tas.lua")
main(function() open("r1_6") jumon(os.getenv("PW")) go("throne") stairs() go("room")
  for i=1,11 do step("down") P("床 %d HP%d",i,R(0xC5)) step("up") end
  go("roomout") step("down",true) go(ROUTE.ow2 and "ow2" or "ow") save("r2_1") shot("end") end)
