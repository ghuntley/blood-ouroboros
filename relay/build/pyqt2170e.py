def tokiilo(s):
 t=s.replace('\\','\\\\').replace('"','\\"').replace('\n','\\n')
 return 'o sitelen e nimi "'+t+'".\n'
labels={'tokiilo':['Toki pi ilo nanpa','olus2000/toki-pi-ilo-nanpa']}
wrap={'tokiilo':tokiilo}
def register(reg):
 reg('tokiilo','python',['-B','/tools/pyqt2170e/tokiilo.py'],[('o sitelen e nimi "he" en nimi "llo".','hello'),('ijo Pin li nanpa tu. ijo Pin li nanpa tu la o sitelen e nimi "yes".','yes'),(tokiilo('a"b\\c\nd\n'),'a"b\\c\nd\n')],'github.com/olus2000/toki-pi-ilo-nanpa')
