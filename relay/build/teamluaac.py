def mycroft(s):
 assert s.endswith('\n') and not any(c in s[:-1] for c in '";\n\r()') and s.isascii()
 return '?- print("'+s[:-1]+'").\n'
wrap={'mycroft':mycroft}
labels={'mycroft':['mycroft','enkiv2/mycroft']}
def register(reg):
 reg('mycroft','lua',['/tools/teamluaac/mycroft.lua'],[('?- add(6,36,X), print(X).\n','42\n'),('?- set(X,hello), print(X).\n','hello\n'),(mycroft('abc\n'),'abc\n')],'github.com/enkiv2/mycroft')
