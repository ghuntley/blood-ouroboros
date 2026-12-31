def encode(s):
 assert s.isascii() and s.endswith('\n') and '\0' not in s
 trans={92:'\\\\',34:'\\"',10:'\\n',9:'\\t',13:'\\r'}
 assert all(ord(x)>=32 or ord(x) in trans for x in s)
 return 'echo("'+s[:-1].translate(trans)+'");\n'
wrap={'torquescript':encode}
labels={'torquescript':['TorqueScript','TorqueScript console expressions / CPython WASI']}
def register(reg):
 reg('torquescript','python',['-B','/tools/atlas38b/torque.py'],[
 ('%v = "aBcDe"; echo(strUpr(getSubStr(%v, 1, 3)) SPC strLen(%v));','BCD 5\n'),
 ('%x=6; %y=%x*7; echo("score:" SPC %y @ "!");','score: 42!\n'),
 ('echo(strReplace("ababa","ab","z") TAB trim(" dog ") NL strLwr("CAT"));','zza\tdog\ncat\n'),
 ('// arithmetic\n$x=8; echo(($x-1)*(2+4));','42\n'),
 (encode('line 1\nline "two"\\\n'),'line 1\nline "two"\\\n')],
 't3ddocs.lukasj.org/scripting/group/group__strings/')
