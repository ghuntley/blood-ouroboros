def latinamachina(s):
    assert s.endswith('\n') and not any(c in s for c in ['"',chr(92),'\r'])
    return ''.join('dic "'+line+'"\n' for line in s[:-1].split('\n'))
wrap={'latinamachina':latinamachina}
labels={'latinamachina':['LatinaMachina','wfast-de/LatinaMachina']}
def register(reg):
    reg('latinamachina','teamrustld',[],[
      ('Productum sit 6 * 7\ndic Productum','42\n'),
      ('dic "Salve"','Salve\n'),
      (latinamachina('a\nb\n'),'a\nb\n')
    ],'github.com/wfast-de/LatinaMachina')
