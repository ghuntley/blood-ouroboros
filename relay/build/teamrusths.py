from json import dumps
def aksara(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'cetak('+dumps(s,ensure_ascii=False)+')\n'
wrap={'aksara':aksara}
labels={'aksara':['Aksara','dextryayers/aksara-lang']}
def register(reg):
 reg('aksara',"teamrusths",[],[('nama = "Dunia"\ncetak("Halo, " + nama + "!")', 'Halo, Dunia!\n'), ('cetak("Hi")', 'Hi\n'), ('cetak("a\\nb")', 'a\nb\n')],'github.com/dextryayers/aksara-lang')
