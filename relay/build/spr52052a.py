def program(*lines):return 'program Demo\n'+'\n'.join(lines)+'\nend\n'
def mimer52(s):
 assert s.endswith('\n') and '\n' not in s[:-1]
 return program('WriteLn("'+s[:-1].replace('"','""')+'")')
wrap={'mimer52':mimer52}
labels={'mimer52':['MimerCode','Line-oriented variables, arithmetic, IF and console output / CPython WASI']}
controls=[(program('local n := 7','n := n * 6','WriteLn(N)'),'42\n'),(program('local x := 20 mod 6','if x = 2 then','WriteLn("ok")','end'),'ok\n'),(program('WriteLn(19 div 3)','WriteLn(9 - 4)'),'6\n5\n'),(mimer52('abc "foo"\n'),'abc "foo"\n')]
negative=program('WriteLn(missing)')
def register(reg):reg('mimer52','python',['-B','/tools/spr52052a/run.py'],controls,'rosettacode.org/wiki/Category:MimerCode?oldid=420337')
