dofile(os.getenv("LUADIR").."/../tas/tas.lua")
main(function() open("r2_1") waitIdle() P("flags %02X",R(0xDF)) go("c16a") chest() go("c16b") stairs() go("c17a") chest() go("c17b") chest() go("c17c") chest() go("c17d") save("r2_2") chestGold(function(g) return g==576 or g==577 end) save("r2_3") shot("end") end)
