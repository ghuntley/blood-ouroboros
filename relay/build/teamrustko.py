def pseint(s):
    assert s.endswith('\n')
    return 'Algoritmo demo\n'+''.join('Escribir '+""", "'", """.join("'"+p+"'" for p in t.split("'"))+'\n' for t in s[:-1].split('\n'))+'FinAlgoritmo\n'
wrap={'pseint':pseint}
labels={'pseint':['PSeInt','ticua07/pseint-rs']}
def register(reg):
    reg('pseint','teamrustko',[],[
      ('Algoritmo prueba\nDefinir x Como Entero\nx <- 6\nEscribir x * 7\nFinAlgoritmo\n','42\n'),
      ('Algoritmo prueba\nEscribir "Hola", " mundo"\nFinAlgoritmo\n','Hola mundo\n'),
      (pseint("a'b\nc\\d\n"),"a'b\nc\\d\n")
    ],'github.com/ticua07/pseint-rs')
