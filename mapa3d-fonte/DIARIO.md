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

## 01/01/2027 · Tião · teste da v46 (ramo `mapa-tiao`)
- **Velocidade no notebook do Jackson: NÃO MEDIDA.** O link de teste abriu em /cidade/ por volta das 9h05, mas a aba parou de responder logo na abertura (nem imagem nem comando por mais de 2 minutos). Depois o Chrome todo não respondeu, e por volta das 9h45 a extensão desconectou. Não dá para dizer se foi o mapa ou o PC. A v46 ainda não tem medição no Chrome dele: a última é da v40 (Raposo 40 de dia; Centro 26 de dia e 20 de noite). Medir antes de publicar outra versão. A aba de teste pode ter ficado aberta.
- Testado no Chromium daqui (código do ramo, 1280x720 e 390x780, com foto de satélite e relevo de mentira e placa por software, então quadros por segundo daqui não valem): /cidade/, /zafira/ e /lancamentos/ abrem, sem erro no console e sem tela preta. Funcionam: busca de bairro, rua e lugar, Voltar, Furtos, Alagou, Como chegar (carro e ônibus), Vídeos, Comentários, Imóveis, Lançamentos, hora (régua, 4 horários, Ver o dia passar, Hora de agora), girar, Passear, Tour, cartão do Zafira, link das plantas, planta Tipo A e noite do Zafira.
- Não testado: o link publicado em si no Chromium (a rede daqui não abre web.app), busca por voz, Onde estou, Andar por dentro da planta, envio de comentário e WhatsApp.
- Peso de um quadro, para comparar depois (chamadas / mil triângulos, 1280x720, 12h30): cidade 262 / 2.351; Centro 236 / 2.717; Zafira 149 / 2.738; Raposo 162 / 2.378.
- Consertado (v47): o texto de dentro da busca aparecia cortado ("Bairro, rua, farn") no PC e no celular. Agora é "Buscar", também quando escolhe zona.
- Para a Maia priorizar: no celular (390x780), com Furtos, Alagou, Imóveis ou Lançamentos ligado, a barra da direita encolhe e corta Imóveis ao meio; Lançamentos some e só aparece rolando a barra.
- Saíram do mapa, por isso não testei: Lugares e Comércio (v45) e Tempo (v46).
- Link de teste vence em 30/01/2027: faltam 29 dias.

## 01/01/2027 · Tião · rodada extra da v46 (mesmo ramo, continua v47)
- Chrome do Jackson desconectado a rodada inteira: velocidade e tempo de abertura no PC dele seguem NÃO MEDIDOS.
- Abertura no Chromium daqui (aproximado: internet limitada a 10 Mbps, placa por software, satélite e relevo de mentira): PC 8,0 s até a tela liberar, 6,8 MB; celular 7,9 s com processador 4x mais lento, 5,6 MB. Sem contar as fotos de verdade.
- Como chegar funciona no PC e no celular: carro, ônibus, a pé, 2 e 3 destinos, comparar, melhor ordem (1h16 virou 1h05), inverter, Onde estou (localização simulada), tocar no mapa, limpar. Sem erro no console.
- Consertado: (1) depois de usar Comparar e voltar para um destino só, o tempo grande sumia; (2) o ônibus dizia "Precisa trocar mais de uma vez" sem ter certeza. Agora diz que não achou linha direta nem com uma troca no mesmo ponto.
- Para a Maia: o ônibus só aceita troca no MESMO ponto. Ex.: São Bento até Campolim dá com uma troca andando uns 190 m (621 ou 160, depois 200, perto da Av. Ipanema), e o mapa não mostra. Pelos dados do ramo, não conferi na Urbes.
- **São Bento até Zona Industrial, 35 min (34,7) contra 27 do Google.** Refeito com os dados do ramo:
  - O mapa vai pelo Centro: 21,6 km. O caminho direto pela Av. Antônio Silva Saladino e Av. General Motors tem 13,1 km.
  - Causa: falta a conversão da General Motors para a Victor Andrew no sentido Zona Industrial, perto de -23.4339, -47.4366. Com uma ligação de teste ali o resultado cai para 31,6 min e 13,1 km. A volta, que não precisa dela, já dá 31,7.
  - A base `av.e.json` não tem nenhuma via secondary_link nem tertiary_link. Provavelmente é esse o motivo, falta confirmar no OpenStreetMap.
  - Sobram uns 5 min de velocidade: 4,6 km desse caminho são ruas sem tipo, contadas a 20 km/h. Não mexi: Éden e Vitória Régia já saem mais rápidos que o Google, então subir tudo piora os outros.
  - Não coloquei a ligação à mão, para não inventar rua. Proposta para Nando e Maia: baixar de novo com secondary_link e tertiary_link, incluir os dois em `V`, gerar `malha.bin` (subir o ?v=) e conferir os 4 trajetos. 3% dos pares de bairros têm ida 5 min ou mais acima da volta; parte pode ser a mesma falta.
- O cartão do bairro (`tempo.bin` e `tm`) ignora mão única e pode dar tempo diferente do Como chegar: diferença de 5 min ou mais em 5% dos pares.
- Há dois bairros chamados Iporanga (zonas diferentes), um com 29 imóveis e outro com 0. Conferir se é isso mesmo.
- Validade do link: o pedido da rodada diz 31/01/2027 (30 dias); o manual ainda diz 30/01.
