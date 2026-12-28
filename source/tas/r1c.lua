dofile(os.getenv("LUADIR").."/../tas/tas.lua")
main(function() open("r1_3") waitIdle() dieHere("down","up",0) save("r1_4") shot("dead") go("throne") stairs() go("stone") stairs() P("石の部屋 map%02X %s 記録 %s",R(0x45),dump(0x3A,2),dump(0x28,18)) go("chest") save("r1_5") P("nt %s stack %s",dump(0x4A,2),dump(0x181,16)) shot("stone") end)
