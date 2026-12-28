dofile(os.getenv("LUADIR").."/../tas/tas.lua")
main(function() jumon(os.getenv("PW")) save("r1_0") go("throne") stairs() P("map%02X %s",R(0x45),dump(0x3A,2)) go("out") step("down",true) P("外 map%02X %s",R(0x45),dump(0x3A,2)) save("r1_1") go("ow") save("r1_2") shot("end") end)
