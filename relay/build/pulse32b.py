"""Fire Dragon text with literal double quotes rendered by concatenation."""
import teamjsaf
def encode(s):
 assert s.endswith('\n')
 t=teamjsaf.Program(''.join('roar "'+ln.replace('"','" + \'"\''+' + "')+'"\n' for ln in s[:-1].split('\n')))
 if hasattr(s,'target'):t.target=s.target
 return t
wrap={'cmra':encode}
labels={'cmra':['CMRA','Fire Dragon direction and inline conditional interpreter / Python WASI']}
controls=[
 ('x bind 3\nroar x + 2 * 4','11.0\n'),
 ('roar "start"\nroar "end"\nsoar','start\nend\nend\nstart\n'),
 ('i bind 0\nflag bind 1\nsniff i < 3 : sniff flag == 0 : dive\nflag bind 0\nsniff flag == 0 : roar i\nsniff flag == 0 : i bind i + 1\nflag bind 1\nsniff i < 3 : sniff flag == 1 : soar','0.0\n1.0\n2.0\n'),
 ('name bind "Joe"\nsniff name == "Joe" : roar "hi " + name','hi Joe\n'),
 (encode('A"B\'C\nD\n'),'A"B\'C\nD\n')]
bad=['roar nothing','roar 1 / 0','sniff 1 : roar','soarhere']
def register(reg):reg('cmra','python',['-B','/tools/pulse32b/fire.py'],controls,'https://pypi.org/project/cmra/0.1.2/')
