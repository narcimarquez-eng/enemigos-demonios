# Escribe el mismo catálogo en los dos repositorios. Cada uno guarda solo sus archivos; los del otro van con enlace completo.
#   python3 reparte.py <enemigos-demonios> <Enemigos-juveniles-/kit-web>
# Los demonios se leen del primero (o del segundo si aún no existe su catálogo); el resto, del segundo.
import json,os,sys,copy
D,J=[p.rstrip('/')+'/' for p in sys.argv[1:3]];G='https://github.com/narcimarquez-eng/';W='https://narcimarquez-eng.github.io/'
REPOS={'Enemigos-juveniles-':dict(github=G+'Enemigos-juveniles-/tree/main/kit-web',web=W+'Enemigos-juveniles-/kit-web/',contiene='100 realistas, 100 juveniles y 35 protagonistas'),'enemigos-demonios':dict(github=G+'enemigos-demonios',web=W+'enemigos-demonios/',contiene='100 demonios salidos de animales')}
cj=json.load(open(J+'catalogo.json'));cd=json.load(open(D+'catalogo.json')) if os.path.exists(D+'catalogo.json') else cj
def casa(e):return 'enemigos-demonios' if e['clase']=='demonio' else 'Enemigos-juveniles-'
E=[e for e in cj['enemigos'] if e['clase']!='demonio']+[e for e in cd['enemigos'] if e['clase']=='demonio'];P=cj['protagonistas'];assert len(E)==300 and len({e['id'] for e in E+P})==len(E)+len(P)
def ficha(e,aqui):
    e=copy.deepcopy(e);r=casa(e);e={k:v for k,v in e.items() if k!='repositorio'};o={}
    for k,v in e.items():
        o[k]=v
        if k=='clase':o['repositorio']=r
    for a in [o['archivos']]+([o['clasico']['archivos']] if o.get('clasico') else []):
        for k in('medio','movil','foto'):
            n=a[k].replace(REPOS[r]['web'],'');a[k]=n if r==aqui else REPOS[r]['web']+n
    return o
def md(aqui):
    L=['# Catálogo de los 300 enemigos y 35 protagonistas','',"Están repartidos en dos repositorios; la columna «Dónde» dice en cuál vive cada uno y enlaza su modelo. Datos completos en `catalogo.json`. Cómo elegir y usar: `AGENTS.md`. El peso es Medio + Móvil.",'','| Repositorio | Qué tiene | Galería |','|---|---|---|']+[f"| [{n}]({r['github']}) | {r['contiene']} | [abrir]({r['web']}galeria.html) |" for n,r in REPOS.items()]+['']
    for t,cl,pl in(('Realistas','realista','realistas'),('Juveniles','juvenil','juveniles'),('Demonios','demonio','demonios'),('Protagonistas','protagonista','protagonistas')):
        l=[ficha(e,aqui) for e in E+P if e['clase']==cl];b='' if l[0]['repositorio']==aqui else REPOS[l[0]['repositorio']]['web'];q=cl=='protagonista'
        L+=[f'## {t}','',f"En [{l[0]['repositorio']}]({REPOS[l[0]['repositorio']]['github']}).",'',f'![{t}]({b}fotos/hoja_{pl}.jpg)','',f'![Habilidades]({b}fotos/habilidades_{pl}.jpg)','','| id | Nombre | '+('Juego | Arma' if q else 'Rango | Elemento | Cuerpo | Comportamiento')+' | Alto (m) | Habilidad | Alcance (m) | KB | Dónde |','|'+'---|'*(9 if q else 11)]
        for e in l:
            h=e['habilidad'];a=e['archivos'];m=[e['juego'],e['arma']] if q else [f"{e['rango']} Nv.{e['nivel']}" if e.get('nivel') else e['rango'],e['elemento'],e.get('cuerpo','—'),e.get('comportamiento','—')]
            L.append('| '+' | '.join([f"`{e['id']}`",e['nombre'],*map(str,m),str(e['medidasM']['alto']),f"**{h['nombre']}**: {h['descripcion']}",str(h['alcanceVisualM']),str(sum(a['kb'])),f"[{e['repositorio']}]({a['medio']})"])+' |')
        L.append('')
    return '\n'.join(L)
for ruta,aqui in((D,'enemigos-demonios'),(J,'Enemigos-juveniles-')):
    fila=lambda l:',\n'.join(json.dumps(ficha(e,aqui),ensure_ascii=False,separators=(',',':')) for e in l);h=dict(version=2,unidades=cj['unidades'],impactoHabilidad=cj['impactoHabilidad'],nota='Están los 335 personajes. `repositorio` dice dónde vive cada uno: si es otro repositorio, sus archivos llevan el enlace completo y el cargador los descarga de allí. Realistas y demonios comparten escala de stats; los juveniles usan otra. Instrucciones en AGENTS.md.',repositorios=REPOS)
    open(ruta+'catalogo.json','w').write(json.dumps(h,ensure_ascii=False)[:-1]+',\n"protagonistas":[\n'+fila(P)+'\n],\n"enemigos":[\n'+fila(E)+'\n]}\n');open(ruta+'CATALOGO.md','w').write(md(aqui))
    f=[a[k] for e in json.load(open(ruta+'catalogo.json'))['enemigos']+P for a in [e['archivos']]+([e['clasico']['archivos']] if e.get('clasico') else []) for k in('medio','movil','foto') if casa(e)==aqui];falta=[x for x in f if not os.path.exists(ruta+x)];print(aqui,'archivos propios',len(f),'faltan',falta[:5])
