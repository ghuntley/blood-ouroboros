from json import dumps
def pfcl(s):
 return dumps(s,ensure_ascii=False)+'\n'
wrap={'pfcl':pfcl}
labels={'pfcl':['PFCL','pfcl-interpreter']}
def register(reg):
 reg('pfcl','teamrustct',[],[('add(6,7)','13'),('add(add(6,7),29)','42'),('"Hi"','Hi')],'codeberg.org/vickov/pfcl')
