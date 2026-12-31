def emit(s):
 assert s.endswith('\n') and '"' not in s and '\n' not in s[:-1] and '\r' not in s
 return 'd H. ::\n  p "'+s[:-1]+'";\n  h 0;\n'
wrap={'asciiscript':emit}
labels={'asciiscript':['ASCIIscript','Independent ASCIIscript indentation, stack and array subset / QuickJS']}
def register(reg):
 reg('asciiscript','qjs',['--std','--script','/tools/orbit13c.js'],[
 ('d H. ::\n  p "Hello world!";\n  h 0;\n','Hello world!\n'),
 ('d F. ::\n  x := 5;\n  y := x;\n  z := 1;\n  w y > z ::\n    x := x * z;\n    z := z + 1;\n  p x;\n  h 0;\n','120\n'),
 ('d A. ::\n  y.4;\n  w z < S.y ::\n    y.z := z * z;\n    u y.z;\n    z := z + 1;\n  o a;\n  p a;\n  o a;\n  p a;\n  h 0;\n','9\n4\n'),
 ('d C. ::\n  i x = 0 ::\n    x := 6 * 7;\n  p x;\n  h 0;\n','42\n'),
 (emit("abc;[def]\\xyz\n"),"abc;[def]\\xyz\n")],'esolangs.org/w/index.php?title=ASCIIscript&oldid=182990')
bad=[b'x;',b'd H. ::\n  p 1',b'd H. ::\n  o x;\n']
