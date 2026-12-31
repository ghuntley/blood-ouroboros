def frame(s):return 'START WITH 0.0\n'+s+'\nTHE END\n'
def enc(s):
    assert s.isascii() and '\r' not in s
    return frame('PRINT "'+s.replace('\\','\\\\').replace('"',r'\Q').replace('\n',r'\n')+'" WITHOUT NEWLINE')
labels={'ahtaliquae':["AH'TALIQUAE ENGLISH",'Independent 0.0 counted loops, arithmetic and text / CPython WASI']}
wrap={'ahtaliquae':enc}
checks=[
(frame('DECLARE A VARIABLE n AND INITIALIZE IT TO 4\nSET VALUE OF n TO n PLUS 3\nPRINT THE VALUE OF n'),'7\n'),
(frame('LOOP THE CODES FOR 3 TIMES:\nPRINT "yes" WITHOUT NEWLINE\nENDLOOP.'),'yesyesyes'),
(frame('PRINT 19 MINUS 2'),'17\n'),
(enc('Test"\\!\n'),'Test"\\!\n')]
def register(reg):
    reg('ahtaliquae','python',['-B','/tools/spire48615c/ah.py'],checks,'esolangs.org/w/index.php?title=AH%27TALIQUAE_ENGLISH&oldid=151126')
