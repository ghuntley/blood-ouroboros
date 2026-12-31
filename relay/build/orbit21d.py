def eso(s):
    assert not any(x in s for x in ('\\n','[espaço]','\r','vale','is the sister','is the brother','is good','vamos procurar viver em igualdade com','w disse: '))
    return 'w is the sister\nw disse: '+s.replace('\n','\\n')+'\nw respondeu\n'
wrap={'esonaldo':eso}
labels={'esonaldo':['Esonaldo','Independent Java-dialect scalar interpreter / CPython WASI']}
ns='a is the brother\nb is the brother\nc is the brother\n'
controls=[
 (ns+'a vale 7\nb vale 13\na e b é igual ao que, c?\nc respondeu','20.0'),
 (ns+'a vale tudo\nb vamos procurar viver em igualdade com a\na vale nada\nb respondeu','1.0'),
 ('s is the sister\ns disse: ab[espaço]cd\\n\ns respondeu','ab cd\n'),
 ('s is the sister\ns disse A\ns respondeu\ns disse B\ns respondeu','AB'),
 (eso('abc\n"test"\n'),'abc\n"test"\n')]
def register(reg):
    reg('esonaldo','python',['-B','/tools/orbit21d/eso.py'],controls,'github.com/710lucas/esonaldo-pereira/tree/a8cd1555dff75f467c99312d4c15243f58c50c50')
