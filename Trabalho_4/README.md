# INF1771 - Trabalho Final: Desafio dos Drones

**Nome do bot:** `Mestre Ibirixii`

## Descrição

Agente que controla um drone em um labirinto (59 x 34) por socket TCP com o servidor do jogo (`atari.icad.puc-rio.br`, porta `8888`). O objetivo é coletar tesouros e powerups, evitar poços e teletransportes e eliminar os adversários. O agente não conhece o mapa e só recebe observações parciais dos sensores.

## Técnica utilizada

**Agente reativo baseado em regras com prioridades (máquina de estados simples) e memória local do mapa.**

O agente não usa busca nem planejamento de caminho. A cada ciclo ele atualiza sua memória com o que sentiu e escolhe a ação pela primeira regra aplicável, da maior para a menor prioridade.

### Memória (zerada a cada partida)

Guardada em `GameAI.py` como conjuntos de coordenadas `(x, y)`:

- `visitadas`: casas por onde o drone já passou.
- `paredes`: casas à frente em que o servidor retornou `blocked`.
- `perigosas`: vizinhos ainda não visitados de uma casa onde houve `breeze` (poço) ou `flash` (teletransporte). Se uma casa sem esses sensores é visitada, seus vizinhos deixam de ser considerados perigosos.
- `tentativas_pegar`: quantas vezes tentou pegar um item em cada casa.

A memória é apagada sempre que o estado do jogador muda, para que nada seja reaproveitado entre partidas ou mapas.

### Regras de decisão (ordem de prioridade)

1. **Pegar item:** se há `blueLight`, `redLight` ou `weakLight` na casa atual, pega o item (até 2 tentativas por casa, para não travar se o item já foi levado).
2. **Atacar:** se há inimigo na linha de tiro (`enemy#N`), atira. Se 6 tiros seguidos não acertarem, para de atirar até a situação mudar (evita atirar em alvo que já morreu).
3. **Reagir a dano:** se levou dano sem ver inimigo, gira até 3 vezes para procurar o atirador e depois ignora o dano por alguns ciclos, para não ficar girando em círculos.
4. **Evitar bloqueios:** se a casa à frente é parede, borda do mapa ou está marcada como perigosa, vira.
5. **Explorar:** anda para frente. Se a casa à frente já foi visitada, com 40% de chance vira para outra direção, o que espalha a exploração.

### Sensores usados

`blocked`, `breeze`, `flash`, `blueLight`, `redLight`, `weakLight`, `enemy#N`, `damage` e `hit`. O sensor `steps` é lido, mas não influencia as decisões.

## Estrutura

- `GameAI.py`: memória e lógica de decisão (onde está a implementação do agente).
- `Bot.py`: comunicação com o servidor (devkit). Alterações feitas: nome do bot e semáforo no `DoDecision`, que só pede uma nova decisão depois de receber a observação do ciclo anterior.
- `Program.py`: ponto de entrada, que inicia o bot.
- Pastas `Socket/`, `dto/` e `Map/`: código de apoio do devkit.

## Como executar

Requisito: Python 3.11.9 (os módulos do devkit são compilados para essa versão).

```
cd py3.11.9
py -3.11 Program.py
```

O programa conecta ao servidor e, quando a partida começa, imprime em tela o log das ações (`Decisão: ...`). Para parar, use `Ctrl+C`.

Para acompanhar o jogo, abra o visualizador do devkit (`visualizar.bat`) apontando para o mesmo servidor.

## Limitações

- O agente é reativo: não infere onde estão os poços nem planeja rotas até itens já vistos.
- A exploração tem componente aleatório, então o desempenho varia de partida para partida.
- Itens avistados a distância não são memorizados, só são coletados quando o drone passa pela casa.
