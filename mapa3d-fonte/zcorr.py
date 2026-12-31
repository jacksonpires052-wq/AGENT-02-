# corrige a zona de cada bairro. Regra: uso da Prefeitura (sorocaba.com.br/bairros-de-sorocaba, conf. 14/11/2026),
# regiao ED do SAAE, e rio Sorocaba separando Leste de Centro/Sul
import json,numpy as np
c=json.load(open('cidade_v35.json'))
rz=[-2700,-2400,-2100,-1800,-1500,-1200,-900,-600,-300,0,300,600,900,1800,2100,2400,2700,3000,3300,3600]
rx=[457,373,256,272,583,648,704,720,540,64,-405,-618,-700,-711,-725,-511,-281,-513,-608,-507]
N={'Parque Residencial Nakamura':1,'Jardim Doutor Tavares':4,'Vila Santana':1,'Ipanema das Pedras':3,'Jardim Novo Mundo':3,'Jardim Europa':2,'Jardim Dona Tereza':5}
ap='Jardim Villa Amato;Conjunto Residencial Aparecidinha;Jardim Nova Aparecidinha;Jardim Josane;Jardim Nikkey;Residencial Bella Flora;Jardim Cambará;Jardim Itatinga;Residencial Morada das Flores;Jardim Residencial Bari;Jardim Residencial Campos dos Amarais'.split(';')
nome=['Centro','Norte','Sul','Oeste','Leste','Industrial']
for b in c['b']:
    n,x,z,k=b[:4]; o=k
    if n in N: k=N[n]
    elif n in ap: k=5
    elif k==1 and x>1100 and z<-7000 and n!='Solar do Vale': k=5
    elif k in(0,1,2) and -2750<z<3650 and x>np.interp(z,rz,rx)+15: k=4
    if k!=o: b[3]=k; print(f'{n}: {nome[o]} > {nome[k]}  ({x},{z})')
json.dump(c,open('cid/cidade.json','w'),ensure_ascii=False,separators=(',',':'))
