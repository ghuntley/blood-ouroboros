import json
def emit(s):
 assert s.endswith('\n')
 return 'a = 1\nif a == 1:\n    print('+json.dumps(s[:-1])+')\nelse:\n    print(a)\nend\n'
wrap={'luathon06':emit}
labels={'luathon06':['Luathon','Mixed Lua and Python conditional block interpreter / QuickJS']}
def register(reg):
 reg('luathon06','qjs',['--std','--script','/tools/arc49706f.js'],[
 ('a = 4 + 5\nif a == 9:\n print(a)\nelse:\n print(0)\nend','9\n'),
 ('g = "gus"\nif g == "amo":\n print("gus")\nelif g = "gus" do\n print("amo")\nelse:\n print("")\nend','amo\n'),
 ('if 0 == 1:\n print(1)\nelse:\n print(2 + 3)\nend','5\n')
 ],'esolangs.org/wiki/Luathon')
bad=[b'end',b'print(x)',b'if 1 == 1:\n print("oops")']
