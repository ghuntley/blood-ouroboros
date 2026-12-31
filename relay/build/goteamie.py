from base64 import b64encode
from goteaml import line
def main(body):
 return "IT'S SHOWTIME\n"+body+"\nYOU HAVE BEEN TERMINATED\n"
def arnoldc(s):
 t=line(s)
 assert not any(x in t for x in ('"',chr(92),'\r','\n'))
 return main('TALK TO THE HAND "'+t+'"')
def dasel(s):
 replacements=[]
 for c in ('"',chr(92),"'",'\n','\r','\t'):
  tag='~RE'+str(ord(c))+'~'
  assert tag not in s
  if c in s:
   s=s.replace(c,tag)
   replacements.append("'"+tag+"',base64d('"+b64encode(c.encode()).decode()+"')")
 return "replace('"+s+"',"+','.join(replacements)+")\n" if replacements else "'"+s+"'\n"
wrap={'arnoldc':arnoldc}
labels={'arnoldc':['ArnoldC','Ouroboros Go (main-program subset)']}
def register(reg):
 a=main("HEY CHRISTMAS TREE x\nYOU SET US UP 3\nGET TO THE CHOPPER x\nHERE IS MY INVITATION x\nGET UP 4\nYOU'RE FIRED 6\nENOUGH TALK\nTALK TO THE HAND x")
 b=main("HEY CHRISTMAS TREE n\nYOU SET US UP @NO PROBLEMO\nGET TO THE CHOPPER n\nHERE IS MY INVITATION 13\nI LET HIM GO 5\nLET OFF SOME STEAM BENNET n\nENOUGH TALK\nTALK TO THE HAND n")
 reg('arnoldc','goteamiearnoldc',[],[(a,'42\n'),(b,'1\n'),(arnoldc('abc\n'),'abc\n')],'github.com/lhartikk/ArnoldC/wiki/ArnoldC')
