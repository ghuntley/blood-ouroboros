import re
def encode(s):
    return chr(96)+s.replace(chr(96),chr(96)+'-60ps'+chr(96))+chr(96)+'\n'
wrap={'improbable':encode}
labels={'improbable':['Improbable','Improbable byte registers, tapes, labels and functions / CPython WASI']}
controls=[('-40:+01pspl','A\n'),('-05SX01-07SX00GpiX01Gpi','57'),('-00@more :+01pi?03!more','123'),('{step :+02 }-41%step ps','C'),(encode('a'+chr(96)+'b\n'),'a'+chr(96)+'b\n')]
bad='-GGps'
def register(reg):
    reg('improbable','python',['-B','/tools/spire48620a.py'],controls,'esolangs.org/w/index.php?title=Improbable&oldid=121632')
