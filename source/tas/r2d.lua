dofile(os.getenv("LUADIR").."/../tas/tas.lua")
main(function() open("r2_4") waitIdle() go("throne") stairs() go("room") for i=1,7 do step("down") P("床 %d HP%d",i,R(0xC5)) step("up") end heal(76) save("r2_5") P("%s",dump(0xB5,19)) go("room2stone") stairs() go("chest") save("r2_6") P("%s 扉と宝箱 %s nt %s",dump(0xB5,19),dump(0x1A,32),dump(0x4A,2)) shot("stone") end)
