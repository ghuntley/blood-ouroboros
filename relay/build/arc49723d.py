import json
def encode(s):
 assert s.endswith('\n')
 return 'O'+json.dumps(s[:-1])+'\n'
controls=[('iiifii[bifd]bs','5'),('ббпв','4'),('i[iiddd]s','0'),('Ø"abc";O"!"','abc!\n'),(encode('a"b\n'),'a"b\n')]
bad='[ii'
# registered
wrap={'eternalgolf':encode}
labels={'eternalgolf':['EternalGolf','EternalGolf basic tape, bracket loops, accumulator and direct output subset / CPython WASI']}
def register(reg):reg('eternalgolf',"python",["-B","/tools/arc49723d.py"],controls,'esolangs.org/w/index.php?title=EternalGolf&oldid=191826')
