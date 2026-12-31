def encode(s):
    assert s.endswith('\n') and 'PARISBREST' not in s
    body=s[:-1]
    assert body==body.strip() and '\n' not in body and '\r' not in body
    return 'PAINAUCHOCOLAT CHOUQUETTE PARISBREST '+body+' PARISBREST CLAFOUTIS BAGUETTE\n'
wrap={'baguette':encode}
labels={'baguette':['Baguette','Baguette# nested-call subset / CPython WASI']}
controls=[
('PAINAUCHOCOLAT CHOUQUETTE PARISBREST value=%d PARISBREST STHONORE CHOUQUETTE 6 7 CLAFOUTIS CLAFOUTIS BAGUETTE','value=42\n'),
('QUATREQUART CHOUQUETTE PARISBREST x PARISBREST 25 CLAFOUTIS BAGUETTE\nPAINAUCHOCOLAT CHOUQUETTE PARISBREST %d PARISBREST CANELE CHOUQUETTE MADELEINE CHOUQUETTE PARISBREST x PARISBREST CLAFOUTIS 17 CLAFOUTIS CLAFOUTIS BAGUETTE','42\n'),
('PAINAUCHOCOLAT CHOUQUETTE PARISBREST %d PARISBREST PAINAURAISIN CHOUQUETTE 50 8 CLAFOUTIS CLAFOUTIS BAGUETTE','42\n'),
(encode('An output with spaces!\n'),'An output with spaces!\n')]
def register(reg):
    reg('baguette','python',['-B','/tools/atlas24c/baguette.py'],controls,'esolangs.org/wiki/Baguette')
