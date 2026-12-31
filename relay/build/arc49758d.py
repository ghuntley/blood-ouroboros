import json
def encode(s):
 assert s.endswith('\n')
 s=s[:-1]
 assert '\n' not in s and '\r' not in s
 return 'nimi li nimi '+s+'\ntoki nimi\n'
wrap={'sitelenilo':encode}
labels={'sitelenilo':['Sitelen ilo','Typed assignment, numeric conditions, labels, jumps, toki output with newline, suli on lists and numbers / CPython WASI']}
controls=[('nimi li nimi pona\ntoki nimi', 'pona\n'), ('ijo li nanpa 0\nijo la ni\n toki ijo\ntoki "a"', 'a\n'), ('a li kulupu [1,0,1]\ntoki pali suli pi a', '3\n'), ('a li nanpa 0\nb li nanpa 1\ntoki pali suli pi a, b', '1.0\n')]
negative='toki nope'
def register(reg):reg('sitelenilo',"python",["-B","/tools/arc49758d/main.py"],controls,'esolangs.org/w/index.php?title=Sitelen_ilo&oldid=96541')
