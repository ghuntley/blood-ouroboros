def moji(s):
 assert s.endswith('\n') and '"' not in s
 return '🌱🖨️ "'+s[:-1]+'" 🔚🌳\n'
wrap={'moji':moji}
labels={'moji':['Moji','ArtFaz/Moji']}
def register(reg):
 reg('moji','python',['-B','/tools/minemj/run.py'],[('🌱🔢 n 👉 6 🔚 🖨️ n ➕ 7 🔚🌳','13\n'),('🌱💬 x 👉 "abc" 🔚 🖨️ x ➕ x 🔚🌳','abcabc\n'),(moji('ab\\c\nd\n'),'ab\\c\nd\n')],'github.com/ArtFaz/Moji/tree/4ae464ec8dccf3bc3b0090ff5bfbbea49587b8df')
def single(s):
 from json import dumps
 assert s.endswith('\n')
 text=dumps(s[:-1],ensure_ascii=False)[1:-1].replace('  ',r'\x20\x20').replace(chr(92)+'"',r'\x22').replace("'",r'\x27')
 return "print('"+text+"');\n"
def bifrost(s):
 return 'pipeline main:\n  max('+single(s)[6:-3]+')\n  -> print()\n'
def ceasy(s):
 import pymmp8
 return single(s).encode("ascii","backslashreplace").decode()
