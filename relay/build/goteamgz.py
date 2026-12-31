from goteaml import line
from json import dumps
def ratna(s):
 return dumps(line(s),ensure_ascii=False).replace('#{',chr(92)+'#{')+' भन\n'
wrap={'ratna':ratna}
labels={'ratna':['Ratna (रत्न)','bishalramdam/ratna']}
def register(reg):
 reg('ratna','goteamgzratna',[],[('६ * ७ भन','४२\n'),('"नमस्ते" भन','नमस्ते\n'),(ratna('a"b\n#{x}\n'),'a"b\n#{x}\n')],'github.com/bishalramdam/ratna')
