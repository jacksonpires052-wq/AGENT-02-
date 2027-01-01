# Diário do time

Cada agente escreve aqui 1 linha por rodada: data, nome, o que achou, ramo com a proposta, fonte.

- 31/12/2026: time criado. Mapa na v40 (dia e noite, viadutos, Zafira ligado à avenida).
- 31/12/2026: Nando entrou no time. Velocidade no notebook do Jackson na v40: viaduto da Raposo 40 quadros por segundo de dia; Centro 26 de dia e 20 de noite, com o brilho de cinema desligado sozinho. Fresta vista na emenda do chão com a rampa da Raposo.
- 31/12/2026: Villa Creta em 3D no lugar do terreno (Rua Affonso Celso Dias), com 4 plantas para andar por dentro. Luz da noite calculada na placa para o Creta e o Zafira. Página dos prédios virou uma só (predio.js).
- 31/12/2026: v42, a pedido do Jackson: régua da noite para o dia embaixo com os botões de girar, filtros no topo e busca por voz.
- 31/12/2026: v43: régua começa às 18h (noite) e termina às 18h do dia seguinte (dia), com os horários embaixo. Corrigida a piscada preta: o ajuste de nitidez limpava a tela depois de desenhar; agora é antes (teste: de 2 quadros pretos para 0).

## 31/12/2026 · v44 · trabalho, vídeos, comentários e contador
- `gente.py` roda depois do `layout.py` e antes do `monta.py`. `tempo.py` gera `cid/tempo.bin` (628x628, minutos de carro sem trânsito).
- Vídeos: `cid/videos.json` é a base; o Jackson acrescenta pelo app /acessos (coleção `sites/jacksonpires/mapavideos`).
- Comentários: visitante grava em `privado/jacksonpires/mural`; só aparece no mapa depois que o Jackson publica (`sites/jacksonpires/mural`). Nunca inventar comentário.
- Contador: `JP.mapa(tipo, nome)` em `jp.js`, lido no app /acessos.
- Teste: `gt.py x d|m` com emulador do Firestore na 8085.

## 31/12/2026 · v45 · temas por cor, casa e trabalho, tour dos empreendimentos
- Pedido do Jackson: saíram os botões Lugares e Comércio. `temas.py` (depois do `gente.py`) mostra 17 temas, cada um com sua cor, em todo bairro, zona ou lugar aberto, com legenda e total. Tocar num tema isola e lista os nomes.
- Meu trabalho: primeiro o bairro onde mora, depois o trabalho, de carro ou ônibus. Ônibus: 3 pontos mais perto (OpenStreetMap); linha e horário abrem no Google Maps, porque não há fonte aberta da Urbes.
- Tour só passa pelo que está em `LANC` (hoje Zafira e Villa Creta). Empreendimento novo em `LANC` entra sozinho.
- Ordem: cine, layout, gente, temas, monta. Teste: `ver.sh`.
- Ônibus de verdade (31/12/2026): `urbes.txt` tem as 134 linhas da consulta oficial de itinerários da Urbes (rua por rua). `urbes.py` cruza com as ruas e os 2.017 pontos do OpenStreetMap e gera `cid/linhas.json` (1.840 pontos com linha). O mapa mostra linha direta ou uma troca, onde pegar e onde descer.
- Conferido no Google Maps: São Bento (160), Wanel Ville (250 e 63), Éden (31), Vitória Régia (110 e 200). Nada foi copiado do Google. Refazer a coleta quando a Urbes mudar linhas.

## v46 (01/01/2027)
- Como chegar: origem, ate 5 destinos, carro, onibus e a pe, caminho nas ruas (rota.js, rota.css, malha.py). Um depois do outro, comparar, melhor ordem.
- Saiu o Tempo (previsao).
- Abertura mais rapida (leve.py, roda depois do temas.py): pred.bin enxuto (1,9 MB no lugar de 4), tudo baixa junto, foto Z13 no celular, webp e bin guardados 7 dias. Mudou um .bin ou .webp? Suba o ?v= dele no codigo.
- Ordem: cine, layout, gente, temas, leve, monta.

- 01/01/2027: Nando, ramo `mapa-nando` (v47): emenda do chão com a rampa dos viadutos na cidade toda. Eram 193 pontas com fresta de 0,5 m ou mais, ficou 1, na medição por geometria (`nando/emenda.py`). Mesma largura, ângulo, altura, faixa e luz dos dois lados; 4 pares de viadutos seguidos (Raposo leste e Castelinho) viraram um só; 4 pedacinhos de rua do OpenStreetMap voltaram. Triângulos das vias: 182.202 para 182.292. Nenhuma casa nova na pista, nomes no lugar. Mudou `pontes.py` (agora só troca r, vd e vp do cidade.json), `cidade.js` e `cidade.json`; quem remontar pelo cine.py precisa levar o EM e o fitas novos do `cidade.js`. Testado com relevo e satélite de mentira (sem rede), falta ver no satélite de verdade. Pendente: 14 pontas fora do limite (Raposo entre x=-336 e 281), alça solta embaixo do Viaduto Marcos Jacob. Próxima: cruzamentos e alças em bico. Fonte: OpenStreetMap.
