dofile(os.getenv("LUADIR").."/../tas/tas.lua")
main(function() open("r1_2") waitIdle() P("開始 map%02X %s poll %d",R(0x45),dump(0x3A,2),pn)
  go("c16a") chest() shot("c1") go("c16b") stairs() go("c17a") chest() go("c17b") chest() shot("c3") go("c17c") chest() go("c17d") chest() shot("c5") save("r1_3") end)
