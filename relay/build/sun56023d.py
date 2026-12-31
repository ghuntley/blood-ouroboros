def encode(s):
 assert "'" not in s and '\n' not in s
 a,b=s.split('__INSERT_TABLE__')
 return "Let head: String = '"+a+"'\nhead.concat('__INSERT_TABLE__').concat('"+b+"')"
controls=[("Let surname: String = 'Smith'\nLet givenname: String = 'Fred'\ngivenname.concat(' ').concat(surname)",'Fred Smith'),("Let a: Integer = 50\nLet b: Integer = (a*100 + 20) div 2\na + b",'2560'),("Let greeting: String = 'Hi!'\ngreeting.concat(greeting)",'Hi!Hi!'),("11 div 3 + 4 * 2",'11')]
bad="Let a: Integer = 'bad'\na"
# registered
wrap={'gello23':encode}
labels={'gello23':['Gello Expression Language','GELLO R2 typed Let, scalar integer expressions, nonnegative div, strings and concat subset / CPython WASI']}
def register(reg):reg('gello23',"python",["-B","/tools/sun56023d.py"],controls,'kb.medical-objects.com.au/display/PUB/GELLO+R2+User+Guide')
