def emit(s):
 assert '\r' not in s
 def quote(text):return "'" + text.replace("'", """'"'"'""") + "'"
 lines=s.split('\n')
 return ''.join('echo '+quote(line)+'\n' for line in lines[:-1])+('echo -n '+quote(lines[-1])+'\n' if lines[-1] else '')
wrap={'hscript':emit}
labels={'hscript':['HScript','Independent Houdini HScript control-flow subset / QuickJS']}
def register(reg):
 reg('hscript','qjs',['--std','--script','/tools/nova06b.js'],[
 ('for i = 1 to 5 step 2\n echo $i\nend','1\n3\n5\n'),
 ('set x = 6\necho -n @$x\nif ( $x > 5 ) then\n echo `$x*7`\nelse\n echo low\nendif','@642\n'),
 ('set i = 0\nwhile ( $i < 3 )\n set i = `$i+1`\n echo -n $i\nend','123'),
 ('foreach i ( a b c )\n echo -n "<${i}>"\nend','<a><b><c>'),
 (emit("a'\n# $foo  `!"),"a'\n# $foo  `!")
 ],'www.sidefx.com/docs/houdini/commands/_guide')
bad=[b'for i = 1 to 3\necho $i',b'echo "unterminated',b'echo `2+`']
