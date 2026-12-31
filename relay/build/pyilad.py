from json import dumps
def ipel(s):
 assert s.isascii()
 return dumps(s)+'u\n'
wrap={'ipel':ipel}
labels={'ipel':['International Phonetic Esoteric Language','bigyihsuan/International-Phonetic-Esoteric-Language']}
def register(reg):
 reg('ipel','python',['-B','/tools/pyilad/run.py'],[('67fu\n','42'),(ipel('MiX Ed\nTest\n'),'MiX Ed\nTest\n')],'github.com/bigyihsuan/International-Phonetic-Esoteric-Language')
