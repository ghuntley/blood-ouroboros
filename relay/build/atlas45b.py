def encode(s):
    assert not set('ඬඩඞඪච\r').intersection(s)
    return 'imposter sus 34\neject "'+s.replace('"','ච').replace('\n','ඬ').replace('\t','ඩ')+'"\n'
wrap={'suscript2':encode}
labels={'suscript2':['Suscript 2.0','Numeric tape, vent stack and loop subset / CPython WASI']}
def register(reg):
    reg('suscript2','python',['-B','/tools/atlas45b/sus.py'],[
        ('imposter sus 3\ndead body reported\neject "ඞ"\nimposter less sus\nred was the imposter','321'),
        ('imposter sus ඬ41\nimposter go into of the vents\namogus goes to the next sus town\nimposter more sus ච\neject "චඬ"','A\n'),
        ('imposter sus ඞB\nimposter very sus 2\nimposter barely sus 3\neject "ඞ"','44'),
        (encode('"Hi"\n'),'"Hi"\n')],'esolangs.org/wiki/Suscript_2.0')
