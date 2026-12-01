# Planejamento de caminho com campos potenciais

Simulação do trabalho da disciplina **BLU3704 – Introdução à Robótica Industrial** (UFSC Blumenau).

O projeto compara o método **clássico** de campos potenciais artificiais (Khatib, 1986) com uma **variante com escape de mínimo local**, que detecta quando o robô trava e aplica uma sequência de passos aleatórios antes de retomar o método normal. A variante é uma versão simplificada da ideia de Barraquand e Latombe (1991).

Autor: Lucas Sampaio Gomes

## Arquivos

| Arquivo | Conteúdo |
|---|---|
| `campos.py` | Implementação: forças de atração e repulsão, regra de movimento, detector de travamento, perturbação aleatória e os cenários A, B e C. Rodando direto, faz um teste rápido (50 execuções por cenário). |
| `run.py` | Experimento completo: 100 execuções por cenário e método, análise de sensibilidade (β e m, cenário C) e geração da figura. |
| `resultados.json` | Resultados do experimento completo (`res`: métricas por cenário e método; `sens`: sucessos por combinação de β e m). |
| `fig_trajetorias.png` | Trajetória de uma execução por cenário e método. |
| `requirements.txt` | Bibliotecas necessárias. |

## Como rodar

Requer Python 3.

```bash
pip install -r requirements.txt

# teste rápido (50 execuções por cenário, poucos segundos)
python campos.py

# experimento completo (100 execuções por cenário, cerca de 5 minutos)
python run.py
```

O `run.py` sobrescreve `resultados.json` e `fig_trajetorias.png`. O teste rápido do `campos.py` usa outras sementes e N = 50, então seus números podem diferir levemente dos de `resultados.json`.

## Cenários (mapa 10 × 10, objetivo em (9, 9))

- **A:** obstáculos espalhados.
- **B:** corredor estreito, com duas fileiras diagonais de obstáculos.
- **C:** obstáculo em U com a abertura voltada para o robô.

A partida é sorteada perto de (1, 1), com variação de ±0,3. As mesmas partidas são usadas nos dois métodos, e as sementes são fixas, então os resultados são reproduzíveis.

## Parâmetros principais

| Parâmetro | Valor | Significado |
|---|---|---|
| `ka` | 1 | ganho de atração |
| `eta` | 2 | ganho de repulsão |
| `rho0` | 1,5 | raio de influência dos obstáculos |
| `alpha` | 0,05 | tamanho do passo normal |
| `eps_g` | 0,1 | distância ao objetivo para considerar que chegou |
| `Kmax` | 3000 | limite de iterações |
| `W` | 20 | janela (passos) do detector de travamento |
| `eps_s` | 0,3 | deslocamento mínimo na janela |
| `eps_F` | 1e-3 | força praticamente nula |
| `beta` | 0,3 | tamanho do passo aleatório |
| `m` | 60 | número de passos aleatórios |

## Resultados (100 execuções por cenário)

| Cenário | Clássico | Com escape |
|---|---|---|
| A | 100 | 100 |
| B | 0 | 100 |
| C | 0 | 79 |

Número de execuções que chegaram ao objetivo. Os cenários foram construídos pelo autor para provocar o travamento, e os parâmetros foram ajustados em testes preliminares, então os resultados valem para esses cenários e não podem ser generalizados.

## Limitações

- Robô pontual, mapa conhecido e obstáculos estáticos.
- Durante a perturbação, o campo é ignorado. A única proteção é descartar passos que terminariam a menos de 0,05 da superfície de um obstáculo.
- "Travado" é definido por um critério de estagnação, e não por uma prova de que há um mínimo local.
- Os tempos foram medidos em Python, em um computador de uso geral.

## Vídeo de demonstração

Link: _(adicionar)_
