def kavga(s):
 assert s.endswith('\n') and '\r' not in s
 return 'MEVZU CIKTI\n'+''.join('"'+line+'" picini "/dev/stdout" sabikasina isle\n' for line in s[:-1].split('\n'))
wrap={'kavgadili':kavga}
labels={'kavgadili':['KavgaDili','ocaloguzkaan/KavgaDili']}
def register(reg):
 reg('kavgadili','python',['-B','/tools/pyilf/run.py'],[('MEVZU CIKTI\nx diye bi pic var degeri 6\nx picini 7 kisiyle tekmele\nBAGIR ULAN x DIYE','LAN: 42\n'),(kavga('A "quote"\nnext\n'),'A "quote"\nnext\n')],'github.com/ocaloguzkaan/KavgaDili')
