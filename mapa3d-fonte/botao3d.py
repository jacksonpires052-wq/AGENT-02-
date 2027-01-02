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
open(S,'w',encoding='utf-8').write(s); print('botao 3D ok')
