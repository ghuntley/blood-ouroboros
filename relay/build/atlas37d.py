def counting(s):
    assert '"' not in s and s.endswith('\n') and '\r' not in s
    return 'when cnt == 0\n'+''.join('  out "'+line+'"\n' for line in s[:-1].split('\n'))+'  halt\n'
wrap={'counting':counting}
labels={'counting':['Counting','Local counter and accumulator interpreter / CPython WASI']}
tests=[
 ('when cnt > 5\n halt\nwhen cnt >= 2\n out cnt\n','2\n3\n4\n5\n'),
 ('when cnt == 0\n acc += 1\nwhen cnt < 6\n acc += 0 - acc + acc * cnt\n out acc\nwhen cnt == 6\n halt','1\n2\n6\n24\n120\n'),
 ('% skip\nwhen cnt % 3 == 2\n acc += 2\n out "x" * acc\nwhen cnt >= 6\n halt','xx\nxxxx\n'),
 ('when cnt == 0\n out 6 * 7 + "!"\n halt\n','42!\n'),
 (counting("hello\n\nworld\n"),"hello\n\nworld\n")]
def register(reg):reg('counting','python',['-B','/tools/atlas37d/counting.py'],tests,'esolangs.org/w/index.php?title=Counting&oldid=117973')

def ocaml(s):
    # SDGScript three stages above disallows a literal quotation mark.
    tag='relay'
    while '|'+tag+'}' in s:tag+='x'
    marker=next(c for c in "@~^!#%+?;|" if c not in s)
    return "let () = print_string (String.concat (String.make 1 (Char.chr 34)) (String.split_on_char '"+marker+"' {"+tag+'|'+s.replace('"',marker)+'|'+tag+'}))\n'
