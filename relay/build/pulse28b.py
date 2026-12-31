def encode(s):
    assert all(ch not in s for ch in ('"','\n','\r'))
    return 'VAR:<x>:"'+s+'"\nOUT:<x>\nNUK:\n'
wrap={'slashist':encode}
labels={'slashist':['Slashist','Typed values and labeled control flow / CPython WASI']}
tests=[
 ('VAR:<x>:{3}\nLOP:TOP\nOUT:<x>\nSUB:<x>:{1}\nCEL:TOP:[<x> != {0}]','321'),
 ('VAR:<x>:"cat"\nVAR:<y>:{1}\nWRT:<x>:<y>\nOUT:<y>','cat'),
 ('VAR:<n>:{37}\nADD:<n>:{5}\nOUT:<n>\nNUK:\nOUT:<n>','42'),
 ('VAR:<x>:"no"\nNCL:YES:[<x> = "yes"]\nNUK:\nLOP:YES\nWRT:"ok":<x>\nOUT:<x>','ok'),
 ('VAR:<x>:{0}\nLOP:TOP\nADD:<x>:{1}\nCEL:FIN:[<x> = {4}]\nELP:TOP\nLOP:FIN\nOUT:<x>','4'),
 (encode("abc:def 'G'"),"abc:def 'G'")]
def register(reg):
    reg('slashist','python',['-B','/tools/pulse28b/slashist.py'],tests,'esolangs.org/w/index.php?title=Slashist&oldid=134580')
bad=['LOP:xx','OUT:<none>','VAR:<n>:"oops"\nADD:<n>:{2}']
payload="a:b + 'test'"
