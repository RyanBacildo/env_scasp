# Verificação Lógica de Explicações em Sistemas de Conformidade Neuro-Simbólicos

<div align="center">

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue.svg?logo=python&logoColor=white)](https://www.python.org/)
[![SWI-Prolog](https://img.shields.io/badge/SWI--Prolog-9.0%2B-orange.svg?logo=prolog&logoColor=white)](https://www.swi-prolog.org/)
[![s(CASP)](https://img.shields.io/badge/s(CASP)-1.1.3-brightgreen.svg)](https://github.com/SWI-Prolog/sCASP)
![Platform](https://img.shields.io/badge/Platform-Linux%20%7C%20macOS%20%7C%20Windows-lightgrey.svg)
![Status](https://img.shields.io/badge/Status-Protótipo%20Funcional%20(v0.1)-success.svg)

> **Projeto de Pesquisa & Implementação — v0.1**  
> **Responsável:** Ryan Lima Bacildo  
> **Projeto:** Neuro-Symbolic Compliance  
> **Mecanismo de Raciocínio:** s(CASP) / SWI-Prolog

</div>

---

## Sumário

- [Verificação Lógica de Explicações em Sistemas de Conformidade Neuro-Simbólicos](#verificação-lógica-de-explicações-em-sistemas-de-conformidade-neuro-simbólicos)
  - [Sumário](#sumário)
  - [1. Visão Geral e Objetivo da Pesquisa](#1-visão-geral-e-objetivo-da-pesquisa)
  - [2. Definição de Explicação Verificável](#2-definição-de-explicação-verificável)
  - [3. Propriedades de Verificação](#3-propriedades-de-verificação)
  - [4. Representação Intermediária Proposta](#4-representação-intermediária-proposta)
    - [4.1. Estados das Evidências](#41-estados-das-evidências)
    - [4.2. Estado da Análise](#42-estado-da-análise)
  - [5. Formalização Lógica e Tratamento da Negação](#5-formalização-lógica-e-tratamento-da-negação)
    - [Distinção Semântica da Negação](#distinção-semântica-da-negação)
  - [6. Cenários Experimentais](#6-cenários-experimentais)
  - [7. Arquitetura do Repositório](#7-arquitetura-do-repositório)
  - [8. Pré-requisitos](#8-pré-requisitos)
    - [Instalação do SWI-Prolog por Sistema Operacional](#instalação-do-swi-prolog-por-sistema-operacional)
  - [9. Inicialização e Instalação (Bootstrap)](#9-inicialização-e-instalação-bootstrap)
    - [O que o `bootstrap.py` faz](#o-que-o-bootstrappy-faz)
  - [10. Guia de Execução (Runner CLI)](#10-guia-de-execução-runner-cli)
    - [10.1. Execução de um Teste Individual](#101-execução-de-um-teste-individual)
    - [10.2. Execução da Suíte Completa de Testes](#102-execução-da-suíte-completa-de-testes)
    - [10.3. Opções Avançadas de Linha de Comando](#103-opções-avançadas-de-linha-de-comando)
  - [11. Logs e Relatórios de Verificação](#11-logs-e-relatórios-de-verificação)
  - [12. Domínios de Aplicação e Generalização](#12-domínios-de-aplicação-e-generalização)
  - [13. Contribuições, Limitações e Trabalhos Futuros](#13-contribuições-limitações-e-trabalhos-futuros)
    - [Contribuições Principais](#contribuições-principais)
    - [Limitações Atuais](#limitações-atuais)
    - [Próximos Passos](#próximos-passos)

---

## 1. Visão Geral e Objetivo da Pesquisa

Este trabalho propõe uma abordagem formal para **representar e verificar explicações** produzidas por sistemas de conformidade neuro-simbólicos.

O objetivo principal é investigar como mecanismos de raciocínio simbólico orientados a restrições e modelos estáveis (com base no **s(CASP)**) podem auditar se as conclusões de conformidade propostas por modelos neurais (LLMs / extratores) são efetivamente sustentadas por suas premissas, regras normativas e evidências documentais disponíveis.

> [!NOTE]
> **Independência de Domínio:** A modelagem lógica foi concebida para ser agnóstica quanto ao domínio de aplicação, sendo reutilizável tanto em licitações públicas quanto em contratos corporativos e auditoria regulatória.

---

## 2. Definição de Explicação Verificável

Uma **explicação verificável** é uma representação estruturada de uma conclusão, de suas premissas de sustentação, das regras de inferência aplicadas e das evidências associadas a essas premissas.

Essa representação permite auditar formalmente:

1. **Derivabilidade lógica:** Se a conclusão decorre logicamente das premissas e regras disponíveis.
2. **Consistência:** Se a base de conhecimento e as premissas apresentam contradições internas.
3. **Suficiência informativa:** Se os dados coletados satisfazem todos os antecedentes normativos.
4. **Fidelidade explicativa:** Se a explicação corresponde rigorosamente à derivação executada pelo motor lógico.
5. **Rastreabilidade factual:** Se cada premissa pode ser mapeada para fontes documentais auditáveis.

> [!IMPORTANT]
> **Distinção Fundamental:** *Validade lógica* e *correção factual* são independentes. Uma conclusão pode ser logicamente válida perante a base formal e, ainda assim, basear-se em fatos extraídos incorretamente do documento bruto pelo módulo neural. A camada de verificação audita a integridade do raciocínio e expõe os pressupostos assumidos.

---

## 3. Propriedades de Verificação

A arquitetura formal estabelece **seis propriedades nucleares**:

| Propriedade | Descrição |
| :--- | :--- |
| **Validade lógica** | A conclusão deve ser demonstrável pelas regras e premissas sem violar restrições de integridade. |
| **Consistência da base** | Fatos e regras não podem produzir inconsistências lógicas ou modelos vazios inaceitáveis. |
| **Detecção de contradições** | Evidências conflitantes (ex.: informação afirmada e negada simultaneamente) devem ser isoladas. |
| **Suficiência de informações** | O estado da análise deve preencher todos os requisitos da norma antes de emitir um veredito definitivo. |
| **Tratamento da negação** | Distinção entre ausência de evidência (NAF), evidência explicitamente contrária (negação forte) e estado indeterminado. |
| **Rastreabilidade documental** | Premissas devem manter vínculos diretos com identificadores e trechos de documentos. |

---

## 4. Representação Intermediária Proposta

Propõe-se uma interface unificada entre o componente de extração neural (LLM) e o motor de inferência simbólico:

```mermaid
flowchart LR
    Doc["Documentos (Contratos / Editais)"] --> Neural["Extrator Neural (LLM)"]
    Neural --> IR["Representação Intermediária"]
    Normas["Regras Normativas"] --> IR
    IR --> sCASP["Motor s(CASP)"]
    sCASP --> Model["Modelos Estáveis + Justificativas"]
    sCASP --> Report["Relatório de Conformidade Auditável"]
```

### 4.1. Estados das Evidências

Em vez de presumir que a ausência de um fato positivo estabelece sua falsidade (pressuposto de mundo fechado irrestrito), o modelo utiliza **estados explícitos**:

- `encontrada` / `found`: A evidência foi localizada e validada no documento.
- `nao_encontrada` / `not_found`: A busca foi exaurida no documento e o item inexiste.
- `desconhecida` / `unknown`: O documento não fornece elementos suficientes para determinar o estado.
- `conflito` / `conflict`: Foram identificadas evidências mutuamente excludentes no mesmo documento.

### 4.2. Estado da Análise

- `completa`: O procedimento de revisão documental foi finalizado em sua totalidade.
- `incompleta`: O documento foi parcialmente analisado ou há seções pendentes de leitura.

---

## 5. Formalização Lógica e Tratamento da Negação

O sistema utiliza a semântica de modelos estáveis com restrições do **s(CASP)** para implementar um raciocínio não-monótono controlado.

```prolog
% Detecção de conflito direto de evidência
conflito_evidencia(D, X) :-
    evidencia(D, X, encontrada),
    evidencia(D, X, nao_encontrada).

% Requisito plenamente atendido
requisito_atendido(D, X) :-
    exige(D, X),
    estado_analise(D, completa),
    evidencia(D, X, encontrada),
    not conflito_evidencia(D, X).

% Não conformidade estrita (exige análise completa)
nao_conforme(D) :-
    exige(D, X),
    estado_analise(D, completa),
    evidencia(D, X, nao_encontrada),
    not conflito_evidencia(D, X).

% Indeterminação por análise incompleta ou evidência desconhecida
indeterminado(D, X) :-
    exige(D, X),
    estado_analise(D, incompleta).

indeterminado(D, X) :-
    exige(D, X),
    evidencia(D, X, desconhecida).
```

### Distinção Semântica da Negação

1. **Negação por Falha (`not`)**: Indica impossibilidade de prova dentro das premissas conhecidas.
2. **Negação Forte (`-`)**: Indica evidência afirmativa em sentido contrário.
3. **Predicados de Estado (`nao_encontrada`, `desconhecida`)**: Impedem que uma simples lacuna de extração seja equivocadamente interpretada como infração contratual.

---

## 6. Cenários Experimentais

O protótipo contempla **quatro cenários formais** de referência implementados em `tests/`:

| Cenário | Arquivo de Teste | Evidência | Análise | Veredito Esperado |
| :---: | :--- | :--- | :--- | :--- |
| **T1** | `t1_atendido.pl` | `encontrada` | `completa` | Requisito Atendido (`requisito_atendido/2`) |
| **T2** | `t2_nao_conforme.pl` | `nao_encontrada` | `completa` | Não Conformidade (`nao_conforme/1`) |
| **T3** | `t3_indeterminado.pl` | `nao_encontrada` | `incompleta` | Análise Indeterminada (`indeterminado/2`) |
| **T4** | `t4_conflito.pl` | `encontrada` e `nao_encontrada` | `completa` | Conflito Detectado (`conflito_evidencia/2`) |

---

## 7. Arquitetura do Repositório

O projeto segue padrões modulares para garantir portabilidade entre sistemas operacionais (Linux, macOS e Windows), dispensando dependência exclusiva de ambientes como o Nix:

```text
env_scasp/
├── bootstrap.py            # Script universal de inicialização ("estilo pub get")
├── main.py                 # Runner CLI universal com auditoria e salvamento
├── README.md               # Especificação teórica e guia do projeto
├── dep/
│   └── scasp/              # Código-fonte e binário compilado do s(CASP)
├── src/
│   ├── tlogical.pl         # Base de conhecimento de produção (fatos e regras)
│   └── demo.pl             # Exemplos de modelagem e regras adicionais
├── tests/
│   ├── t1_atendido.pl      # Query do Cenário T1 (Atendido)
│   ├── t1_atendidos.pl     # Alias de compatibilidade do T1
│   ├── t2_nao_conforme.pl  # Query do Cenário T2 (Não conforme)
│   ├── t3_indeterminado.pl # Query do Cenário T3 (Indeterminado)
│   └── t4_conflito.pl      # Query do Cenário T4 (Conflito de evidências)
└── results/
    ├── suite_summary.txt   # Resumo da última execução da suíte completa
    └── *_result.txt        # Logs individuais detalhados de cada consulta
```

---

## 8. Pré-requisitos

- **Python 3.8+** instalado no sistema.
- **SWI-Prolog (versão 8.4 ou superior)** acessível no terminal (`swipl`).
- **Git** (opcional, utilizado pelo bootstrap para clonagem automática caso necessário).

### Instalação do SWI-Prolog por Sistema Operacional

- **Debian / Ubuntu:**

  ```bash
  sudo apt update && sudo apt install swi-prolog
  ```

- **Fedora / RHEL:**
  
  ```bash
  sudo dnf install pl
  ```

- **Arch Linux:**
  
  ```bash
  sudo pacman -S swi-prolog
  ```

- **macOS (Homebrew):**
  
  ```bash
  brew install swi-prolog
  ```

- **Windows (Winget / Chocolatey):**
  
  ```powershell
  winget install SWI-Prolog.SWI-Prolog
  # ou via Chocolatey:
  choco install swi-prolog
  ```

---

## 9. Inicialização e Instalação (Bootstrap)

O script `bootstrap.py` atua de forma análoga a gerenciadores como `pub get` ou `cargo build`: ele prepara e valida todo o ambiente de forma totalmente automatizada.

```bash
python3 bootstrap.py
```

### O que o `bootstrap.py` faz

1. **Detecta o Sistema Operacional:** Identifica Linux, macOS ou Windows.
2. **Verifica o SWI-Prolog:** Checa a presença e a versão do `swipl`. Caso ausente, imprime as instruções específicas para o seu sistema.
3. **Autocura do Código-fonte:** Se o repositório foi compartilhado sem a pasta `dep/scasp`, clona automaticamente a versão estável do s(CASP) via Git.
4. **Compilação Universal:** Compila o executável `scasp` diretamente via SWI-Prolog, dispensando `make` no Windows ou ambientes restritivos.
5. **Autoteste de Integridade:** Valida a execução do binário recém-gerado com `--version`.

---

## 10. Guia de Execução (Runner CLI)

O ponto de entrada universal para interagir com o motor s(CASP) é o `main.py`.

### 10.1. Execução de um Teste Individual

Para rodar uma consulta pontual:

```bash
python3 main.py tests/t1_atendido.pl -s0
```

> [!TIP]
> **Compatibilidade:** Sintaxes com o prefixo `scasp` ou nomes alternativos também são aceitas de forma transparente:
>
> python3 main.py scasp tests/t1_atendido.pl -s0
>

O script detecta que o arquivo em `tests/` possui apenas a consulta (`?- ...`) e **injeta automaticamente a base formal de regras** (`src/tlogical.pl`), exibindo o modelo estável correspondente:

```text
▶ Executando: dep/scasp/scasp -s0 src/tlogical.pl tests/t1_atendido.pl

% Query
?- requisito_atendido(t1, licenca_ambiental).
% ――――――――――――――――――――――――――――――――――――――――――――――――――――――――――――――――――――――
%                         Answer 1 (0.000 sec)                          
% ――――――――――――――――――――――――――――――――――――――――――――――――――――――――――――――――――――――
% Model
{ not conflito_evidencia(t1,licenca_ambiental),
  estado_analise(t1,completa),
  exige(t1,licenca_ambiental),
  requisito_atendido(t1,licenca_ambiental),
  evidencia(t1,licenca_ambiental,encontrada),
  not evidencia(t1,licenca_ambiental,nao_encontrada)
}
true
```

### 10.2. Execução da Suíte Completa de Testes

Para auditar todos os cenários implementados de uma única vez:

```bash
python3 main.py test
```

O comando executa todos os testes presentes em `tests/`, verifica a existência de modelos estáveis e apresenta o sumário em tempo real:

```text
=================================================================
🧪 Executando Suíte de Testes (5 testes encontrados)
📁 Base lógica: src/tlogical.pl
=================================================================
🔍 Teste: t1_atendido.pl      -> ✅ SUCESSO (Modelo Encontrado) (0.046s)
🔍 Teste: t2_nao_conforme.pl   -> ✅ SUCESSO (Modelo Encontrado) (0.045s)
🔍 Teste: t3_indeterminado.pl  -> ✅ SUCESSO (Modelo Encontrado) (0.047s)
🔍 Teste: t4_conflito.pl       -> ✅ SUCESSO (Modelo Encontrado) (0.044s)
=================================================================
🏁 Fim dos Testes: 5/5 com modelos estáveis encontrados.
```

### 10.3. Opções Avançadas de Linha de Comando

```text
Opções:
  --base <arquivo>   Especifica uma base de conhecimento alternativa (padrão: src/tlogical.pl).
  --no-base          Não injeta a base padrão (útil para arquivos autossuficientes).
  --no-save          Não grava o log da consulta no diretório results/.
  --tree             Gera a árvore de justificação detalhada no terminal.
  --human            Exibe a justificação em linguagem natural simplificada.
  --html=<arquivo>   Gera relatório navegável interativo em HTML.
  -sN / -n N         Número máximo de modelos estáveis a retornar (0 para todos).
```

Exemplo com árvore de justificação:

```bash
python3 main.py tests/t1_atendido.pl -s0 --tree
```

---

## 11. Logs e Relatórios de Verificação

Todas as execuções do `main.py` geram registros rastreáveis na pasta `results/`:

1. **Relatórios Individuais (`results/<nome_teste>_<timestamp>.txt`):**
   - Data, hora e comando exato de execução.
   - Tempo decorrido em milissegundos.
   - Código de retorno e saída completa do s(CASP) com o modelo estável.

2. **Sumário da Suíte (`results/suite_summary.txt`):**
   - Visão consolidada com status (`SUCESSO` / `FALHA`), tempo de processamento e apontamento para os logs individuais de cada cenário.

---

## 12. Domínios de Aplicação e Generalização

A arquitetura lógica é intencionalmente desacoplada do vocabulário estrito de contratos:

- **Licitações Públicas:**
  - `exige(Edital, certidao_negativa_tributaria)`
  - `evidencia(Edital, certidao_negativa_tributaria, encontrada)`
- **Contratos e Convênios:**
  - `exige(Contrato, garantia_execucao)`
  - `evidencia(Contrato, garantia_execucao, nao_encontrada)`
- **Conformidade Regulatória (LGPD / Compliance Financeiro):**
  - `exige(Operacao, consentimento_titular)`
  - `evidencia(Operacao, consentimento_titular, desconhecida)`

---

## 13. Contribuições, Limitações e Trabalhos Futuros

### Contribuições Principais

1. **Ambiente Portável & Autônomo:** Execução do s(CASP) em qualquer SO sem atrelamento exclusivo ao ecossistema Nix.
2. **Definição Operacional de Explicação Verificável:** Critérios para auditar respostas de modelos de linguagem.
3. **Mecanismo de Desambiguação de Negação:** Separação entre ausência de dados e infração regulatória.
4. **Pipeline Automatizado de Testes:** Suíte reproduzível de cenários de conformidade.

### Limitações Atuais

- A ligação entre os trechos de texto bruto (offsets de PDFs de contratos) e os identificadores simbólicos ainda requer anotação manual ou extrator neural externo.
- Resolução dinâmica de múltiplos conflitos entre cláusulas de precedência normativa.

### Próximos Passos

- Integração da API de extração via LLM gerando diretamente as asserções Prolog.
- Implementação de exportador de árvores de justificação s(CASP) para formatos consumíveis por interfaces visuais (JSON / Graphviz / React).

---

<div align="center">

**Neuro-Symbolic Compliance Project**  
*Ryan Lima Bacildo · Pesquisa em Verificação Lógica e IA Simbólica*

</div>
