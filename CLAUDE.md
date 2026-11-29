# CLAUDE.md

Este repositório é o **centro de controle** dos meus projetos de estudo paralelos. Ele não guarda o material de estudo, que fica na pasta de cada projeto (`C:\www\...`). Aqui ficam a prioridade, a agenda, o status e o histórico.

Objetivo: avançar em todos os projetos de forma sustentável, sem deixar nenhum para trás.

## Estrutura

```
PAINEL.md                  Prioridade, modo, horário, onde estou, próximo passo e último contato de cada projeto + alertas
plano/analise.md           Diagnóstico de cada projeto, ordem de prioridade, sequência e temporadas
plano/plano-diario.md      Grade semanal da temporada atual, regras de dia ruim, calendário de marcos
plano/metodo.md            Regras do método (temporadas, modos foco/ativo/manutenção/hibernação)
projetos/<slug>.md         Ficha de cada projeto (objetivo, onde estou, próximo passo, marcos, histórico)
registro/AAAA-MM.md        Log de sessões, uma linha por sessão
revisoes/AAAA-Www.md       Revisões semanais (semana ISO)
templates/                 Modelos de ficha de projeto e de revisão semanal
ferramentas/varredura.py   Varredura das pastas dos projetos (commits, arquivos alterados, alertas); só leitura
projetos.txt               Lista original (legado; a fonte da verdade agora são PAINEL.md + projetos/)
```

## Conceitos

- **Temporada:** período de 1 a 3 meses com um projeto em **foco**. Atual: **T1 — Reta final ABDI (12/11 → 20/12/2026)**. Próxima: **T2 — Reta final Pós IA (21/12/2026 → 18/02/2027)**; depois **T3 — Ofensiva USD (22/02/2027 →)**.
- **Modos:** foco · ativo · manutenção (a cada 2 semanas) · hibernação (com data de volta). Inglês, Temperança, Saúde (`my-health`) e Literatura são **hábitos** com gatilho fixo e não disputam blocos.
- **Bloco 1** = 60 min (projeto em foco); **Bloco 2** = 30–45 min (projeto do dia). **Semana A/B** = semana ISO par/ímpar.
- **Divisão de papéis:** este repositório decide *quando* e *quanto*; o plano próprio de cada projeto (campo `plano-proprio` da ficha) decide *o quê*.

## Fluxos que você (Claude) deve executar

**"O que estudo hoje?"**
Pela data de hoje e pela grade de `plano/plano-diario.md`, diga o que vai em cada horário (manhã, Bloco 1, Bloco 2 considerando Semana A/B, noite). Para cada um, mostre o "Próximo passo" da ficha. Alerte sobre marcos do calendário nos próximos 7 dias e projetos ativos ou em manutenção com mais de 14 dias sem contato.

**"Registrar sessão"** (ex.: "50 min de LLM, li o cap. 7 até 7.3, próximo: 7.4")
1. Adicione uma linha em `registro/AAAA-MM.md` (crie o arquivo do mês, se não existir, com o mesmo cabeçalho).
2. Na ficha do projeto: atualize "Onde estou" e "Próximo passo" e acrescente uma linha ao "Histórico".
3. No `PAINEL.md`: atualize a linha do projeto e a data "Atualizado em".
Se o usuário não disser o próximo passo, pergunte. É a regra mais importante do método.

**"Revisão semanal"** (domingo)
Comece rodando `python ferramentas/varredura.py --desde <segunda-feira da semana> --detalhes` (com `PYTHONIOENCODING=utf-8` no Windows) para ver o que mudou em cada pasta, e reconstitua no `registro/` as sessões que só deixaram rastro na pasta. Crie `revisoes/AAAA-Www.md` a partir do modelo, preenchido com dados de `registro/`. Compare o que foi feito com a grade, liste projetos esfriando e os marcos dos próximos 14 dias, e proponha ajustes. Só aplique depois que o usuário confirmar.

**Fim de temporada / novo prazo**
Refaça `plano/analise.md` (pode ler as pastas dos projetos para isso), defina modos e escreva a nova grade em `plano/plano-diario.md`. Atualize fichas e PAINEL.

**Novo projeto / pausar / concluir**
Use `templates/projeto.md` e adicione ao PAINEL. Pausar = modo hibernação **com data de volta**. Concluir = `status: concluido` + linha no histórico.

## Convenções

- Escreva em português (pt-BR).
- Datas sempre absolutas, no formato `AAAA-MM-DD`; semanas no padrão ISO (`2026-W46`).
- Slug do projeto = nome da pasta (exceto `ingles` e `pos-ia`).
- Mantenha PAINEL, fichas e plano diário coerentes entre si a cada alteração.
- **Pastas dos projetos em `C:\www\...`:** pode ler quando for preciso (análise, revisão); **não edite** sem pedido explícito.
- Não invente progresso: o que for desconhecido fica como "A DEFINIR".
- Neste ambiente, escreva arquivos com as ferramentas Write/Edit ou com PowerShell. Arquivos gravados pelo Bash não persistiram no disco.
