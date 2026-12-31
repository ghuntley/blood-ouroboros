def source(s):
    return '[MAIL]\ngo\n[LINK]\n[COPY]\n[PROG]\ngo > '+s.replace('"','""').replace('|','"|').replace('$','"$').replace('\n','|')
wrap={'noisett11':source}
labels={'noisett11':['Noisett','Single-Nut mailbox, wildcard matching, message creation and self delivery / Python WASI']}
reject=('[PROG]\nmissing', 'invalid rule')
def register(reg):
    reg('noisett11','python',['-B','/tools/arc49711d/main.py'],[('[MAIL]\nhello James\n[PROG]\nhello * > Hi $1', 'Hi James'), ('[MAIL]\ngo\n[PROG]\ngo < count 7\ncount * > $1$1', '77'), ('[MAIL]\nA:B\n[PROG]\n*:* > $2$1', 'BA')],'esolangs.org/w/index.php?title=Noisett&oldid=75543')
