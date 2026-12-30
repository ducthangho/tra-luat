import sys; import packet_loop_test as T, packet_loop_test_manh as M
ten=sys.argv[1:]
print(M.chay(T,["sr1985_n1_dung"],lambda ds:set(ten)))
