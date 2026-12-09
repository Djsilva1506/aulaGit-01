"""Quando cada fala começa (segundos). Gera falas.js para a animação."""
import json, os
here = os.path.dirname(os.path.abspath(__file__))
STARTS = {'n1': 0.3, 'n2': 4.9, 'f1': 7.0, 'm1': 9.1, 'n3': 11.5, 'n4': 19.4, 'm2': 27.0, 'n5': 30.4}
DUR = 43.0
if __name__ == '__main__':
    v = json.load(open(os.path.join(here, 'vozes.json')))
    out = []
    for f in v:
        toks = f['texto'].replace('...', '…').split()
        assert len(toks) == len(f['words']), f['nome']
        out.append(dict(nome=f['nome'], quem=f['quem'], start=STARTS[f['nome']], tokens=toks, words=f['words']))
    open(os.path.join(here, 'falas.js'), 'w').write('const FALAS = ' + json.dumps(out, ensure_ascii=False) + ';\nconst DUR = %s;\n' % DUR)
    print('ok')
