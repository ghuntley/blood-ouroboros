"""Languages with identical interpreter sources under guest and native Python."""
def python_ports(rows):
    return {row['id'] for row in rows if '/tools/esohost/main.py' in row['args']}
