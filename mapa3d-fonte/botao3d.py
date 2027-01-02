"""Poe o botao Sorocaba 3D embaixo do Buscar. Uso: botao3d.py ENTRADA SAIDA. So o link de teste usa: o site real espera o ok do Jackson."""
import sys
E,S=sys.argv[1:3]; s=open(E,encoding='utf-8').read()
CSS='.s3d{position:relative;display:flex;align-items:flex-end;justify-content:space-between;gap:12px;height:132px;margin-top:12px;padding:14px;border-radius:14px;overflow:hidden;text-decoration:none;color:#fff;text-align:left;isolation:isolate}.s3d img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:50% 40%;z-index:-2;transition:transform .6s}.s3d::before{content:"";position:absolute;inset:0;z-index:-1;background:linear-gradient(0deg,rgba(8,14,22,.88) 0%,rgba(8,14,22,.45) 45%,rgba(8,14,22,0) 80%)}.s3d:hover img{transform:scale(1.04)}.s3d b{display:block;font-size:21px;line-height:1.15;letter-spacing:-.01em}.s3d small{display:block;font-size:13.5px;line-height:1.35;color:#eef2f5;margin-top:2px}.s3d i{flex:none;font-style:normal;font-weight:700;font-size:14.5px;background:#fff;color:#22262c;border-radius:10px;padding:11px 16px}.s3d:focus-visible{outline:3px solid #22262c;outline-offset:3px}'
A='<p id="hb-erro" class="hb-erro" hidden></p></form>'
B='<p id="hb-erro" class="hb-erro" hidden></p><a class="s3d" href="/cidade/"><img src="/s3d.webp" alt="" width="1040" height="450"><span><b>Sorocaba 3D</b><small>Ande pela cidade e entre nos apartamentos</small></span><i aria-hidden="true">Entrar</i></a></form>'
K='#hb .abas .ab-cc{position:relative'
if 'class="s3d"' not in s:
    assert s.count(A)==1 and s.count(K)>=1,'a pagina inicial mudou: conferir o lugar do botao'
    s=s.replace(A,B).replace(K,CSS+'\n'+K,1)
# "Ver em 3D" nos lancamentos que tem maquete: cartao da busca, vitrine e pagina do lancamento
def um(a,b):
    global s
    assert s.count(a)==1,'mudou no site: '+a[:70]; s=s.replace(a,b)
if 'const TEM3D=' not in s:
    um('let TODOS = [], CAR_NOMES','const TEM3D={"Zafira":["zafira","/zafira/"],"Villa Creta":["creta","/creta/"],"Mirage Itavuvu":["itav"],"Mirage Clube":["camp"],"Apoena":["apoe"],"Morada do Horto":["hort"],"Morada Boa Vista":["boav"],"Campos Dourados":["dour"],"Lago de Davos":["davo"],"Veredas":["vere"]}, d3=i=>i.lanc&&Object.prototype.hasOwnProperty.call(TEM3D,i.nome)?TEM3D[i.nome]:null, d3u=t=>t[1]||"/dentro/?p="+t[0], CUBO=`<svg class="svg" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.5l8.5 4.8v9.4L12 21.5l-8.5-4.8V7.3zM3.5 7.3L12 12l8.5-4.7M12 12v9.5"/></svg>`;\nlet TODOS = [], CAR_NOMES')
    um('<div class="cond">Entrega ${entregaTxt(i.entrega)}</div>`:""}\n','<div class="cond">Entrega ${entregaTxt(i.entrega)}</div>`:""}${d3(i)?`<a class="v3d" href="${d3u(d3(i))}" aria-label="Ver o ${esc(i.nome)} em 3D">${CUBO}Ver em 3D</a>`:""}\n')
    um('<small>${esc(onde(i))}</small></div></a>`).join("")}</div></section>`:""}\n    ${tipos.length','<small>${esc(onde(i))}</small>${d3(i)?`<em class="t3d">${CUBO}Tem 3D</em>`:""}</div></a>`).join("")}</div></section>`:""}\n    ${tipos.length')
    um('data-sc>Ver parcelas</a>`:""}\n','data-sc>Ver parcelas</a>`:""}\n      ${d3(i)?`<a class="s3d s3p" href="${d3u(d3(i))}"><img src="/lancamentos/${d3(i)[0]}.webp" alt="" width="1200" height="900"><span><b>Veja o ${esc(i.nome)} em 3D</b><small>Conheça o prédio e entre no apartamento. Imagem ilustrativa.</small></span><i aria-hidden="true">Ver em 3D</i></a>`:""}\n')
    um(K,'.v3d{display:flex;align-items:center;justify-content:center;gap:8px;min-height:46px;margin-top:12px;border-radius:10px;background:#22262c;color:#fff;font-weight:700;font-size:15px;text-decoration:none}.v3d:hover{background:#3a4049}.v3d .svg,.t3d .svg{width:18px;height:18px;flex:none;fill:none;stroke:currentColor;stroke-width:1.9;stroke-linejoin:round}.t3d{display:inline-flex;align-items:center;gap:5px;margin-top:8px;padding:4px 9px;border-radius:7px;background:#22262c;color:#fff;font-style:normal;font-weight:700;font-size:12px}.t3d .svg{width:14px;height:14px}.s3p{height:190px;margin:4px 0 16px}\n'+K) if s.count(K)==1 else sys.exit('K')
open(S,'w',encoding='utf-8').write(s); print('botao 3D e Ver em 3D ok')
