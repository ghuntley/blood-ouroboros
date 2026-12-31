def niflheim(s):
    assert '"' not in s
    return 'saga run varmi 8;opinn "'+s+'";bradna;\n'
wrap={'niflheim':niflheim}
labels={'niflheim':['Niflheim','Wells, frost and warmth interpreter / Python WASI']}
samples=[('saga a varmi 10;telja 2*3+4;bradna;','14'),('saga b varmi 20;kveda n frost 1 = 11;opinn n;n=42;telja n;bradna;','B11'),('saga c varmi 10;opinn "lost";brenna 7;ef 2 {telja 3;} annars {telja 42;}bradna;','lost42'),('saga d varmi 2;opinn "lost";bradna;',''),(niflheim('Hi\n'),'Hi\n')]
bad=['saga a varmi 8;opinn 1','saga a varmi 8; ??','saga a varmi 8;telja ;']
def register(reg):
    reg('niflheim','python',['-B','/tools/comet51a/niflheim.py'],samples,'esolangs.org/w/index.php?title=Niflheim&oldid=203570')
