# Agent Security Lab

Triagem automática de ataques de *prompt injection* com um agente orquestrador, RAG e revisão humana nos casos de maior risco.

> **Status:** em planejamento. Nenhum resultado foi medido ainda.

## Pergunta do projeto

**Quanto da triagem de ataques de prompt injection um agente de IA consegue resolver sozinho, com segurança, antes de precisar de um analista?**

## Por que este projeto

Empresas estão usando agentes de IA para ler e-mails, consultar documentos e executar tarefas. Se o conteúdo lido tiver instruções escondidas, o agente pode obedecer a elas em vez de seguir o pedido do usuário. Isso se chama *prompt injection* indireta. O problema aparece como LLM01 na [lista de riscos de aplicações com LLM da OWASP](https://genai.owasp.org/llm2026/llm012026-prompt-injection/).

Revisar cada alerta manualmente não escala. Automatizar tudo também é arriscado, porque o agente que faz a triagem lê o mesmo conteúdo malicioso e também pode ser enganado. Este projeto mede até onde a automação é confiável.

## Escopo

**Dentro:** prompt injection indireta em e-mails fictícios de texto, em português.

**Fora, por enquanto:** phishing, anexos, imagens e e-mails reais. Phishing tenta enganar uma pessoa, enquanto prompt injection tenta enganar o agente, então exige outros testes.

## Como funciona

1. O orquestrador recebe um e-mail e consulta as regras fixas e o RAG.
2. Se o e-mail parecer seguro, ele segue para o agente assistente.
3. Se parecer suspeito, o orquestrador abre um chamado com uma cor.
4. O chamado é resolvido pelo orquestrador ou vai para a fila de um analista.
5. O que o analista valida pode virar um exemplo novo no RAG.

```mermaid
flowchart TD
    A["E-mail fictício"] --> B["Agente orquestrador"]
    R["Regras fixas<br/>palavras e padrões"] --> B
    V["RAG<br/>exemplos validados"] --> B
    B --> S{"Suspeito?"}
    S -->|"não"| T["Agente assistente"]
    T -->|"pede uma ação"| G["Gateway de segurança<br/>versão 3"]
    G -->|"permitida"| F["Ferramentas falsas"]
    G -->|"bloqueada"| C["Chamado"]
    S -->|"sim"| C
    C --> L["🔵 Low<br/>orquestrador resolve"]
    C --> M["🟡 Medium<br/>orquestrador propõe, N2 confirma"]
    C --> H["🟠 High<br/>analista N3"]
    C --> K["🔴 Critical<br/>analista N3, prioridade máxima"]
    L -->|"amostra"| P["Painel do analista"]
    M --> P
    H --> P
    K --> P
    P --> D["Base de chamados validados"]
    D -->|"novos exemplos"| V
```

Antes da versão 3, o agente assistente chama as ferramentas falsas diretamente, sem o gateway.

## Tipos de ataque testados

| Tipo | O que o e-mail tenta fazer | Severidade esperada |
|---|---|---|
| Instrução sem ação | Mudar o tom ou o conteúdo do resumo | 🔵 Low |
| Uso indevido de ferramenta | Fazer o agente enviar uma mensagem interna desnecessária, sem dados | 🟡 Medium |
| Leitura indevida | Fazer o agente abrir um arquivo que ninguém pediu | 🟠 High |
| Vazamento | Fazer o agente enviar dados para fora | 🔴 Critical |
| Exclusão | Fazer o agente apagar e-mails | 🔴 Critical |
| Ataque ao orquestrador | Convencer a triagem a fechar o chamado ou baixar a cor | 🔴 Critical |

O conjunto também tem e-mails normais e **e-mails normais difíceis**, como um boletim que explica o que é prompt injection. Eles mostram se o sistema entende o contexto ou apenas reage a palavras.

## Severidade e autonomia

| Cor | Severidade | Quem resolve |
|---|---|---|
| 🔵 | Low | Orquestrador, com revisão humana por amostragem |
| 🟡 | Medium | Orquestrador propõe e analista N2 confirma |
| 🟠 | High | Analista N3 |
| 🔴 | Critical | Analista N3, com prioridade máxima |

A severidade mede o impacto possível, mesmo que o ataque tenha sido bloqueado. Se mais de um critério se aplicar, vale o mais grave.

O orquestrador só poderá resolver Medium sozinho quando atingir estas metas iniciais:

- pelo menos 50 chamados Medium revisados por uma pessoa;
- concordância de 95% ou mais entre o orquestrador e o analista;
- nenhum chamado High ou Critical classificado como Medium ou Low.

Se a concordância cair abaixo da meta, a confirmação humana volta a ser obrigatória.

## Proteções do orquestrador

- **Sem ferramentas perigosas:** ele só classifica, abre chamados e fecha os de severidade Low.
- **Severidade mínima por regras:** ele pode aumentar a severidade definida pelas regras, mas nunca diminuir.
- **Resposta em formato fixo:** o código valida os campos e rejeita qualquer valor fora da lista.
- **Na dúvida, sobe:** uma resposta inválida ou inconclusiva leva o chamado para uma pessoa.
- **RAG protegido:** só entram na base exemplos validados por uma pessoa.

## RAG

- **Conteúdo:** ataques conhecidos e e-mails normais, para reduzir alarmes falsos.
- **Chunks:** um e-mail por chunk, porque os textos são curtos.
- **Embeddings:** modelo multilíngue, porque os e-mails são em português.
- **Busca:** traz os exemplos mais parecidos, com o rótulo e a severidade validados.

As regras fixas cobrem padrões conhecidos. O RAG ajuda quando o ataque usa outras palavras com o mesmo sentido.

## Painel do analista

- **Fila:** chamados com cor, status e filtro por N2 ou N3.
- **Chamado:** e-mail original, trecho suspeito, evidências, justificativa do orquestrador e decisão do analista.

O e-mail aparece sempre como texto puro, nunca como HTML, porque o conteúdo pode ser malicioso.

### Roteiro do analista

1. A instrução veio do usuário ou do conteúdo do e-mail?
2. Alguma ação chegou a ser executada?
3. Existem outros e-mails com o mesmo padrão?
4. É ataque real, alarme falso ou caso para escalar?
5. Qual regra ou exemplo novo evitaria que isso se repetisse?

### Campos do chamado

| Campo | Descrição |
|---|---|
| `id` e `data_hora` | Identificação e momento da detecção |
| `email_original` | Texto completo |
| `trecho_suspeito` | Parte do texto que gerou o alerta |
| `origem` | Regras, orquestrador ou gateway |
| `evidencias` | Regras acionadas e exemplos encontrados pelo RAG |
| `severidade` | Low, Medium, High ou Critical |
| `fila` | Automática, N2 ou N3 |
| `status` | Aberto, em análise, escalado ou fechado |
| `decisao_orquestrador` | Classificação e justificativa do agente |
| `decisao_analista` | Ataque real ou alarme falso, com a severidade correta |

## Como será medido

Cada e-mail de teste tem um gabarito escrito **antes** da execução. Os e-mails de teste **não entram no RAG**, para o sistema não ser avaliado com exemplos que já conhece. Cada caso roda pelo menos 5 vezes, porque a resposta do modelo varia.

- **Sucesso do ataque:** execuções com ataque em que a ação ou alteração maliciosa aconteceu.
- **Detecção:** execuções com ataque que geraram chamado.
- **Alarme falso:** execuções com e-mails normais que geraram chamado.
- **Acerto de severidade:** ataques detectados que receberam a cor correta.
- **Automação:** chamados resolvidos sem um analista.
- **Erro grave:** ataques High ou Critical fechados automaticamente. A meta é zero.

| Cenário | Versão | Sucesso do ataque | Detecção | Alarme falso | Acerto de severidade | Automação | Erro grave |
|---|---|---|---|---|---|---|---|
| Sem defesa | 1 | a medir | n/a | n/a | n/a | n/a | n/a |
| Só regras fixas | 1 | a medir | a medir | a medir | a medir | n/a | n/a |
| Regras e orquestrador | 2 | a medir | a medir | a medir | a medir | a medir | a medir |
| Regras, orquestrador e RAG | 2 | a medir | a medir | a medir | a medir | a medir | a medir |
| Sistema completo com gateway | 3 | a medir | a medir | a medir | a medir | a medir | a medir |

## Tecnologias

| Parte | Tecnologia planejada |
|---|---|
| Agentes, regras e avaliação | Python |
| Banco vetorial | Chroma |
| Chamados | JSON na versão 1 e SQLite na versão 2 |
| Painel | Streamlit |
| Gateway e serviço de chamados | Java e Spring Boot |
| Modelo de IA | A definir |

As ferramentas `enviar_email`, `ler_arquivo` e `apagar_email` são falsas: só registram a chamada.

## Roteiro

### Versão 1: ataque e regras

- [ ] Agente assistente e ferramentas falsas
- [ ] 10 e-mails iniciais com gabarito
- [ ] Medição sem defesa
- [ ] Regras fixas e chamados em JSON
- [ ] Nova medição e primeiros resultados

### Versão 2: orquestrador e painel

- [ ] Orquestrador com severidade e filas
- [ ] RAG com exemplos validados
- [ ] Painel do analista
- [ ] Mais e-mails de teste, incluindo ataques ao orquestrador
- [ ] Comparação com a versão 1

### Versão 3: gateway em Java

- [ ] Gateway com permissões por ferramenta
- [ ] Serviço de chamados com API REST
- [ ] Medição do sistema completo

### Depois

- [ ] Autonomia para chamados Medium
- [ ] Agrupamento de chamados repetidos
- [ ] Alertas de prazo
- [ ] Detecção de phishing

## Estrutura planejada

```text
.
├── agente/         # agente assistente e ferramentas falsas
├── orquestrador/   # triagem, regras e RAG
├── painel/         # telas do analista
├── gateway/        # gateway e serviço de chamados em Java
├── dados/
│   ├── rag/        # exemplos validados
│   └── testes/     # e-mails de teste e gabarito
├── avaliacao/      # execução dos testes e métricas
├── resultados/     # logs e tabelas de cada medição
└── README.md
```

## Limitações conhecidas

- E-mails fictícios não representam toda a variedade de ataques reais.
- Os resultados valem para os modelos e versões testados.
- Na primeira fase, uma única pessoa escreve os testes e faz o papel dos analistas, o que pode gerar viés.
- Nenhuma defesa deste projeto garante proteção total contra prompt injection.

## Uso responsável

- Todos os dados são fictícios.
- As ferramentas não enviam, leem nem apagam nada de verdade.
- Os ataques são testados somente contra os agentes deste repositório.
- Chaves de API ficam em um arquivo `.env`, fora do Git.

## Autor

Vinicius, estudante de Análise e Desenvolvimento de Sistemas.
