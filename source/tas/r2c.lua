dofile(os.getenv("LUADIR").."/../tas/tas.lua")
main(function() open("r2_3") waitIdle() dieHere("down","up",4) save("r2_4") shot("dead") end)
