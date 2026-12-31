import json,re
def dan(s):
 return ''.join("eat ('c)("+str(ord(t))+")----\n" if len(t)==1 or t.isdigit() or t.startswith(':') else "eat (')("+t+")----\n" for t in re.findall(r'[^)\n]+|[)\n]',s))
wrap={'dango':dan}
labels={'dango':['Dango','Independent Dango V1 dumpling raw text, integers, conversions, arithmetic, fetch, remove and eat / python WASI']}
negative='eat'
controls=[('eat (+)(7)(6)----', '13'), ("eat ('c)(65)----", 'A'), ('fetch 0 (9)----\neat eat', '99')]
def register(reg):reg('dango','python',['-B', '/tools/spire48616d/main.py'],controls,'esolangs.org/wiki/Dango')
