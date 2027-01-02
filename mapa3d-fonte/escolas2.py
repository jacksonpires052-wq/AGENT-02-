# junta o Enem 2025 de todas as escolas (particulares e publicas) ao escolas.json. Rodar depois do escolas.py
# fonte: melhorescola.com.br/escola/ranking-enem/sao-paulo/sorocaba (dados do Inep, mesma conta da AIO). Lido em 02/01/2027
import json,re,unicodedata
nm=lambda s:re.sub(r'[^a-z0-9 ]',' ',unicodedata.normalize('NFD',s).encode('ascii','ignore').decode().lower())
ST=set('professor professora doutor doutora senador monsenhor escola ee em etec de da do dos das e estadual municipal colegio ensino'.split()); tk=lambda s:set(nm(s).split())-ST
L=json.load(open('dados/enem2025.json')); p='../mapa3d/cidade/escolas.json'; D=json.load(open(p)); D['e']=[o for o in D['e'] if not o.get('novo')]
B={nm(b[0]):(b[1],b[2]) for b in json.load(open('../mapa3d/cidade/cidade.json'))['b']}
# particulares: nome certo, bairro, x, z (posicao do OpenStreetMap). Sem posicao: centro do bairro, marcado como aproximado
PV={'colégio uirapuru':0,'colégio coc santa rosália':1,'Colégio Ser Sorocaba':2,'sorocaba colegio ensino infantil e fundamental':3,'Colégio Santa Escolástica':4,
'anglo sorocaba':('Colégio Anglo Sorocaba',(-1910,3334)),'colégio veritas - jardim são paulo':('Colégio Véritas, Jardim São Paulo','Vila Espírito Santo'),'Colégio Salesiano São José':('Colégio Salesiano São José','Vila Independência'),'colégio ápice':('Colégio Ápice','Vila Carvalho'),'Colégio Ose':('Colégio OSE',(-1568,802)),
'objetivo sorocaba unidade centro 2 - ensino médio':('Colégio Objetivo, Centro',(-1927,1226)),'colégio dom aguirre':('Colégio Dom Aguirre',(-2028,236)),'Colégio O Farol':('Colégio O Farol',(-296,-1039)),'Colégio Montesso':('Colégio Montesso','Vila Jardini'),'talentos colegio':('Colégio Talentos','Vila Jardini'),
'Colégio Adventista Sorocaba':('Colégio Adventista, Jardim Guadalajara',(-4627,3333)),'veritas ensino medio':('Colégio Véritas, ensino médio',(-980,-711)),'objetivo sorocaba unidade zona norte':('Colégio Objetivo, Zona Norte',(-3688,-4693)),'colégio politécnico de sorocaba':('Colégio Politécnico',(-2775,1477)),
'Colégio Renascer':('Colégio Renascer','Central Parque'),'centro educacional sesi 123':('Sesi, Mangal',None),'colégio primeiro mundo':('Colégio Primeiro Mundo','Vila Nova Sorocaba'),'escola luminova':('Escola Luminova',(-3468,-3708)),'Colegio Tableau Sorocaba':('Colégio Tableau','Vila Hortência'),'senac sorocaba':('Senac Sorocaba',(1324,2354)),'colegio unico':('Colégio Único',None),'Colégio Nippo':('Colégio Nippo','Centro')}
PB={'ifsp - campus sorocaba':('Instituto Federal, IFSP','F',(-7371,3838),'Jardim Europa'),'sorocaba escola tecnica estadual de':('Etec Armando Pannunzio','E','Jardim Parada do Alto',0),'bairro do eden':('EE Bairro do Éden','E','Éden',0),'ceeja norberto soares ramos professor':('CEEJA Professor Norberto Soares Ramos','E',(-223,1813),'Vila Hortência')}
PB['ifsp - campus sorocaba']=PB['ifsp - campus sorocaba'][:3]+('',)
V=[];fora=[];ok=0
for r in L:
    n,m=r['n'],round(r['m'],1)
    if r['p']:
        q=PV[n]
        if isinstance(q,int): o={**D['t'][q]}; assert abs(o['m']-m)<.15,(n,o['m'],m); V.append(o); continue
        if q[1] is None: fora.append(q[0]); continue
        ap=isinstance(q[1],str); x,z=B[nm(q[1])] if ap else q[1]
        V.append(dict(n=q[0],b=r['b'].title().replace(' Sao ',' São ').replace('Hortencia','Hortência').replace('Leao','Leão').replace('Faculdade','Faculdade').replace('Cecilia','Cecília').replace('Camilo','Camilo').replace('Independência','Independência') if r['b'] else '',x=x,z=z,m=m,pv=1,**({'ap':1} if ap else {})))
    elif n in PB:
        a,rr,q,bb=PB[n]; ap=isinstance(q,str); x,z=B[nm(q)] if ap else q
        D['e'].append(dict(n=a,r=rr,b=q if ap else bb,x=x,z=z,i=[0,0,0],a=0,m=m,novo=1,**({'ap':1} if ap else {})))
    else:
        a=tk(n); c=[o for o in D['e'] if a==tk(o['n']) or len(a&tk(o['n']))/len(a|tk(o['n']))>=.99]; assert len(c)==1,(n,[o['n'] for o in c]); c[0]['m']=m; ok+=1
for o in V: o['b']={'Jardim Novo Horizonte':'','Vila Espirito Santo':'Vila Espírito Santo','Jardim Santa Rosalia':'Santa Rosália','Vila Adelia':'Vila Adélia'}.get(o['b'],o['b'])
D['v']=V; json.dump(D,open(p,'w'),ensure_ascii=False,separators=(',',':')); print(len(V),'particulares;',ok,'publicas com Ideb e Enem; sem lugar certo:',fora)
