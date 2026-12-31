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
