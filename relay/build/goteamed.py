import re
def butter(s):
 assert chr(34) not in s and chr(10) not in s
 return 'run main()\n print("'+s+'")\n/func\n'
def tgtl(s):
 return ''.join('write [wire '+str(ord(t))+'];' if j%2 else 'write `'+t+'`;' for j,t in enumerate(re.split(r'(["`\n\t])',s)) if t)
wrap={'butter':butter}
labels={'butter':['Butter','XfYang-handsome/Butter']}
def register(reg):
 reg('butter','goteamedbutter',[],[('run main()\n print(mul(6,7))\n/func\n','42'),(butter('abc'),'abc')],'github.com/XfYang-handsome/Butter')
