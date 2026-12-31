def emit(s):
    assert s.endswith('\n') and '\r' not in s
    return ''.join('put_line("'+line.replace('"','""')+'");\n' for line in s[:-1].split('\n'))
wrap={'sparforte':emit}
labels={'sparforte':['SparForte','SparForte script and structured control subset / CPython WASI']}
def register(reg):
    reg('sparforte','python',['-B','/tools/pulse18d/run.py'],[
        ('n : integer := 0;\nfor i in 1 .. 3 loop\n n := n + i;\nend loop;\nif n = 6 then\n put_line("yes");\nelse\n put_line("no");\nend if;','yes\n'),
        ('s : string := "";\nfor i in reverse 1 .. 4 loop\n s := s & "x";\nend loop;\nput(s);','xxxx'),
        ('a : integer := 3;\nwhile a > 0 loop\n put("OK");\n a := a - 1;\nend loop;\nnew_line;','OKOKOK\n'),
        ('if 9 mod 2 = 0 then\n put("even");\nelsif 9 > 1 then\n put("odd");\nend if;','odd'),
        (emit('Test "q"; -- \\\nline\n'),'Test "q"; -- \\\nline\n')],'fossies.org/linux/sparforte/doc/ref_flow.html')
