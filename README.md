# Ambiente de Execução e Experimentação s(CASP) no SWI-Prolog

<div align="center">

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue.svg?logo=python&logoColor=white)](https://www.python.org/)
[![SWI-Prolog](https://img.shields.io/badge/SWI--Prolog-9.0%2B-orange.svg?logo=prolog&logoColor=white)](https://www.swi-prolog.org/)
[![s(CASP)](https://img.shields.io/badge/s(CASP)-1.1.3-brightgreen.svg)](https://github.com/SWI-Prolog/sCASP)
![Platform](https://img.shields.io/badge/Platform-Linux%20%7C%20macOS%20%7C%20Windows-lightgrey.svg)

</div>

---

## Sumário

- [1. Visão Geral do Projeto](#1-visão-geral-do-projeto)
- [2. O que é o s(CASP) e Como Ele Funciona no Prolog](#2-o-que-é-o-scasp-e-como-ele-funciona-no-prolog)
  - [2.1. Diferença entre Prolog Padrão e s(CASP)](#21-diferença-entre-prolog-padrão-e-scasp)
  - [2.2. Avaliação Orientada a Metas (Goal-Directed) sem Grounding](#22-avaliação-orientada-a-metas-goal-directed-sem-grounding)
  - [2.3. Tratamento de Negação (`not` vs `-`)](#23-tratamento-de-negação-not-vs--)
  - [2.4. Modelos Estáveis e Árvores de Justificativa](#24-modelos-estáveis-e-árvores-de-justificativa)
- [3. Estrutura do Repositório](#3-estrutura-do-repositório)
- [4. Instalação e Preparação com o `bootstrap.py`](#4-instalação-e-preparação-com-o-bootstrappy)
  - [4.1. O que o `bootstrap.py` Faz](#41-o-que-o-bootstrappy-faz)
  - [4.2. Pré-requisito: SWI-Prolog no Sistema](#42-pré-requisito-swi-prolog-no-sistema)
  - [4.3. Executando o Bootstrap](#43-executando-o-bootstrap)
- [5. Como o Código Funciona em Detalhes](#5-como-o-código-funciona-em-detalhes)
  - [5.1. `bootstrap.py` — Automação de Dependências e Compilação](#51-bootstrappy--automação-de-dependências-e-compilação)
  - [5.2. `main.py` — Runner CLI, Injeção de Regras e Auditoria](#52-mainpy--runner-cli-injeção-de-regras-e-auditoria)
  - [5.3. `src/tlogical.pl` e `src/demo.pl` — Base de Fatos e Regras Lógicas](#53-srctlogicalpl-e-srcdemopl--base-de-fatos-e-regras-lógicas)
  - [5.4. `tests/` — Consultas de Teste Isoladas](#54-tests--consultas-de-teste-isoladas)
  - [5.5. `teste.pl` — Exemplo de Raciocínio com Aves e Negação](#55-testepl--exemplo-de-raciocínio-com-aves-e-negação)
  - [5.6. `results/` — Diretório de Resultados e Auditoria](#56-results--diretório-de-resultados-e-auditoria)
- [6. Guia Prático de Execução](#6-guia-prático-de-execução)
  - [6.1. Execução de uma Consulta Individual](#61-execução-de-uma-consulta-individual)
  - [6.2. Execução de Toda a Suíte de Testes (`test`)](#62-execução-de-toda-a-suíte-de-testes-test)
  - [6.3. Opções e Flags do CLI](#63-opções-e-flags-do-cli)
- [7. Exemplo de Saída e Interpretação](#7-exemplo-de-saída-e-interpretação)

---

## 1. Visão Geral do Projeto

Este repositório fornece um ambiente completo, portável e autônomo para desenvolvimento, execução e teste de programas em lógica usando o **s(CASP)** integrado ao **SWI-Prolog**.

O projeto resolve os principais desafios de utilização do s(CASP):
1. **Configuração simplificada das dependências:** Um script de bootstrap (`bootstrap.py`) que verifica o ambiente, clona o código-fonte do s(CASP) caso necessário e compila o binário standalone nativo em qualquer sistema operacional (Linux, macOS e Windows).
2. **Execução ergonômica de consultas:** Um runner CLI em Python (`main.py`) que localiza o motor s(CASP), associa automaticamente a base de conhecimento às consultas de teste e salva os resultados em arquivos de log com data e hora.
3. **Automação de testes:** Execução em lote de suítes de testes lógicos com verificação de modelos estáveis e geração de sumário consolidado.

---

## 2. O que é o s(CASP) e Como Ele Funciona no Prolog

O **s(CASP)** (*constraint Answer Set Programming*) é um sistema de raciocínio de programação em lógica sob a semântica de modelos estáveis (*stable models* / ASP), com suporte a restrições e avaliação orientada a objetivos (*goal-directed*).

### 2.1. Diferença entre Prolog Padrão e s(CASP)

No **Prolog padrão (SLD-resolution)**:
- A avaliação segue uma estratégia estritamente dedutiva com retrocesso (*backtracking*).
- A negação é implementada via **Negação por Falha Finita** (*Negation as Failure - NAF*). Se o Prolog não consegue provar `P`, ele assume que `\+ P` é verdadeiro (pressuposto de mundo fechado irrestrito).
- Programas com dependências circulares de negação (por exemplo, `p :- \+ q.` e `q :- \+ p.`) causam loops infinitos ou falhas de terminação.

No **s(CASP)**:
- O motor resolve programas com a semântica de **Modelos Estáveis** (ASP - *Answer Set Programming*).
- Consegue avaliar programas com negação mútua sem entrar em loop, retornando os múltiplos modelos estáveis válidos (ex.: um modelo onde `p` é verdadeiro e outro onde `q` é verdadeiro).
- Suporta **restrições de integridade** (`:- Objetivo.`), que descartam modelos nos quais o objetivo seja satisfeito.

### 2.2. Avaliação Orientada a Metas (Goal-Directed) sem Grounding

A maioria dos sistemas ASP tradicionais (como Clingo ou DLV) exige uma etapa prévia de **grounding**: o programa inteiro precisa ser instanciado para todas as constantes finitas antes de encontrar as respostas. Isso impede o uso de domínios infinitos ou termos compostos não instanciados.

O **s(CASP)** adota uma estratégia **goal-directed** (orientada à consulta executada):
- Ele parte da consulta `?- query.` e computa apenas a porção do programa relevante para satisfazê-la.
- **Dispensa a etapa de grounding global**, permitindo variáveis livres nas respostas e termos não instanciados.
- Integra restrições lineares sobre variáveis contínuas (módulos CLP).

### 2.3. Tratamento de Negação (`not` vs `-`)

O s(CASP) distingue formalmente duas formas de negação:

1. **Negação por Falha (`not`)**: 
   - Denota ausência de informação positiva.
   - `not p` é assumido se `p` não puder ser provado consistentemente no modelo.
2. **Negação Clássica / Forte (`-`)**:
   - Denota conhecimento explícito de falsidade.
   - `-p` significa que há uma prova ou fato explícito de que `p` é falso.

Isso permite modelar raciocínio com mundos parciais, onde uma informação pode ser:
- Positiva (`p`).
- Falsa explicitamente (`-p`).
- Desconhecida / Indeterminada (não se tem nem `p`, nem `-p`).

### 2.4. Modelos Estáveis e Árvores de Justificativa

Para cada consulta bem-sucedida, o s(CASP) entrega:
1. **Model (Conjunto de Fatos/Hipóteses):** O conjunto consistente de predicados verdadeiros e negações que formam a resposta estável.
2. **Justification Tree (Árvore de Prova):** Uma árvore estruturada detalhando todas as regras e submetas aplicadas para provar a consulta ou para justificar a consistência dos termos negados (`not`).

---

## 3. Estrutura do Repositório

```text
env_scasp/
├── bootstrap.py            # Prepara dependências e compila o binário standalone do s(CASP)
├── main.py                 # Runner CLI: executa consultas, suíte de testes e grava logs
├── README.md               # Documentação técnica do ambiente e do código
├── teste.pl                # Exemplo conceitual simples de negação em s(CASP) (aves que não voam)
├── dep/
│   └── scasp/              # Código-fonte oficial e binário compilado do s(CASP)
│       ├── scasp           # Binário executável standalone (Linux/macOS) ou scasp.exe (Windows)
│       ├── Makefile        # Arquivo de build nativo
│       └── prolog/scasp/   # Módulos SWI-Prolog que implementam o motor s(CASP)
├── src/
│   ├── tlogical.pl         # Base lógica de fatos e regras (usada como base padrão)
│   └── demo.pl             # Demonstração autossuficiente contendo fatos, regras e queries
├── tests/
│   ├── t1_atendido.pl      # Consulta de teste: requisito atendido
│   ├── t1_atendidos.pl     # Alias de compatibilidade do teste 1
│   ├── t2_nao_conforme.pl  # Consulta de teste: não conformidade
│   ├── t3_indeterminado.pl # Consulta de teste: indeterminação
│   └── t4_conflito.pl      # Consulta de teste: conflito de evidências
└── results/
    ├── suite_summary.txt   # Resumo da última execução da suíte completa de testes
    └── *_result.txt        # Logs com timestamp de cada consulta individual executada
```

---

## 4. Instalação e Preparação com o `bootstrap.py`

### 4.1. O que o `bootstrap.py` Faz

O arquivo `bootstrap.py` é responsável por configurar todo o ambiente de forma automática e multiplataforma:

1. **Cria Diretórios Essenciais:** Garante a existência das pastas `results/`, `src/` e `tests/`.
2. **Checa o SWI-Prolog:** Verifica se o `swipl` está instalado no sistema e se é uma versão compatível (versão 8.4 ou superior).
3. **Autocura do Código do s(CASP):** Verifica se `dep/scasp/prolog/scasp/main.pl` existe. Se não existir, clona automaticamente o repositório oficial do s(CASP) via Git (`https://github.com/SWI-Prolog/sCASP.git`).
4. **Instala o Pacote no SWI-Prolog:** Identifica o diretório de pacotes de usuário do SWI-Prolog (`~/.local/share/swi-prolog/pack/`) e vincula a pasta `dep/scasp` como pacote `scasp`, permitindo o uso nativo de `:- use_module(library(scasp)).` no `swipl`.
5. **Compila o Binário Standalone:** Compila o executável `scasp` (ou `scasp.exe` no Windows) utilizando o próprio SWI-Prolog:
   ```bash
   swipl --no-pce --undefined=error -O -o scasp -c prolog/scasp/main.pl
   ```
   Dispensa utilitários externos como Make ou compiladores C no Windows. Caso a compilação direta falhe em Linux/macOS, o script tenta `make` como alternativa.
6. **Permissões de Execução e PATH:** Em sistemas Unix, concede permissão de execução (`chmod +x`) e disponibiliza o comando `scasp` em `~/.local/bin/scasp`.
7. **Autoteste de Verificação Completo:** Valida tanto o executável standalone (`scasp --version`) quanto a importação direta no SWI-Prolog (`swipl -g "use_module(library(scasp)), halt."`).

### 4.2. Pré-requisito: SWI-Prolog no Sistema

O único pré-requisito externo é ter o **Python 3.8+** e o **SWI-Prolog** instalados:

- **Ubuntu / Debian:**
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
- **Windows (Winget ou Chocolatey):**
  ```powershell
  winget install SWI-Prolog.SWI-Prolog
  # ou
  choco install swi-prolog
  ```

### 4.3. Executando o Bootstrap

Na raiz do repositório, execute:

```bash
python3 bootstrap.py
```

*(No Windows: `python bootstrap.py`)*

Saída esperada:

```text
=================================================================
Bootstrap do Ambiente s(CASP) (Universal / Portavel)
=================================================================
[SUCESSO] SWI-Prolog encontrado: SWI-Prolog version 9.2.9 for x86_64-linux
[SUCESSO] Codigo-fonte do s(CASP) localizado em: .../env_scasp/dep/scasp
[INFO] Configurando o pacote s(CASP) no SWI-Prolog...
[SUCESSO] Pacote s(CASP) ja vinculado em: .../swi-prolog/pack/scasp
[SUCESSO] Binario compilado do s(CASP) ja existe: .../env_scasp/dep/scasp/scasp
[SUCESSO] Comando 'scasp' disponibilizado em: .../.local/bin/scasp
[SUCESSO] Teste do binario standalone concluido: % s(CASP): version 1.1.3 on SWI-Prolog 9.2.9
[SUCESSO] Teste do modulo Prolog 'library(scasp)' concluido com sucesso!

=================================================================
[SUCESSO] Ambiente preparado com sucesso!
Tanto o comando standalone quanto a biblioteca library(scasp) estao prontos.
=================================================================
```

---

## 5. Como o Código Funciona em Detalhes

### 5.1. `bootstrap.py` — Automação de Dependências e Compilação

O script possui funções modulares:
- `check_swipl()`: Usa `shutil.which` para localizar `swipl` ou `swipl.exe` e executa `--version` para registrar a versão instalada.
- `print_swipl_instructions()`: Identifica o SO (`platform.system()`) e exibe o comando de instalação adequado caso o `swipl` não seja encontrado.
- `ensure_scasp_source()`: Garante a presença do código-fonte em `dep/scasp`. Se a pasta estiver vazia ou inexistente, aciona `git clone --depth 1`.
- `install_scasp_pack()`: Consulta dinamicamente o SWI-Prolog para obter o diretório de pacotes de usuário (`get_swipl_pack_dir()`) e vincula a versão compatível do s(CASP) diretamente na pasta de pacotes do Prolog.
- `build_scasp()`: Invoca o SWI-Prolog para compilar o executável standalone (`scasp` ou `scasp.exe`).
- `setup_path_symlink()`: Cria link do executável em `~/.local/bin` para permitir invocar `scasp` diretamente de qualquer pasta no terminal.
- `test_installation()`: Roda o teste duplo: verifica `scasp --version` e testa o carregamento da biblioteca executando `swipl -g "use_module(library(scasp)), halt."`.

### 5.2. `main.py` — Runner CLI, Injeção de Regras e Auditoria

O `main.py` simplifica o ciclo de execução do s(CASP):

- **Localização do Binário (`get_scasp_command`):**
  1. Primeiro verifica se existe o binário local em `dep/scasp/scasp(.exe)`.
  2. Em segundo, busca por `scasp` no `PATH` global do sistema.
  3. Em terceiro, tenta invocar `swipl scasp`.
- **Resolução de Caminhos (`resolve_file_path`):**
  Permite passar apenas o nome do arquivo (ex.: `t1_atendido.pl`) sem precisar digitar o caminho completo `tests/t1_atendido.pl`. Também suporta singular e plural de forma transparente.
- **Injeção Automática de Base (`run_single_query`):**
  Ao executar um teste pontual (que contém apenas a consulta `?- ...`), o script verifica se uma base já foi especificada. Se não houver sido informada, injeta automaticamente `src/tlogical.pl`. Caso o usuário não queira essa injeção, basta usar a flag `--no-base`.
- **Persistência de Logs:**
  Cada consulta tem sua saída (incluindo comando, tempo de execução e código de retorno) salva na pasta `results/` com timestamp (`<teste>_<YYYYMMDD_HHMMSS>.txt`). Pode ser desativado com `--no-save`.
- **Modo Suíte de Testes (`run_all_tests`):**
  Acionado com `python3 main.py test`. Executa todos os arquivos `.pl` contidos na pasta `tests/`, checa se o modelo estável foi gerado com sucesso e consolida o relatório em `results/suite_summary.txt`.

### 5.3. `src/tlogical.pl` e `src/demo.pl` — Base de Fatos e Regras Lógicas

A base de conhecimento `src/tlogical.pl` ilustra o uso de s(CASP) com negação e restrições:

```prolog
:- use_module(library(scasp)).

% --- FATOS (Exemplos de instancias t1, t2, t3, t4) ---
contrato(t1).
exige(t1, licenca_ambiental).
estado_analise(t1, completa).
evidencia(t1, licenca_ambiental, encontrada).

contrato(t2).
exige(t2, licenca_ambiental).
estado_analise(t2, completa).
evidencia(t2, licenca_ambiental, nao_encontrada).

contrato(t3).
exige(t3, licenca_ambiental).
estado_analise(t3, incompleta).
evidencia(t3, licenca_ambiental, nao_encontrada).

contrato(t4).
exige(t4, licenca_ambiental).
estado_analise(t4, completa).
evidencia(t4, licenca_ambiental, encontrada).
evidencia(t4, licenca_ambiental, nao_encontrada).

% --- REGRAS DEDUTIVAS ---

% Conflito: evidencia marcada como encontrada e nao encontrada simultaneamente
conflito_evidencia(D, X) :-
    evidencia(D, X, encontrada),
    evidencia(D, X, nao_encontrada).

% Atendido: exigido, analise completa, encontrada e SEM conflito
requisito_atendido(D, X) :-
    exige(D, X),
    estado_analise(D, completa),
    evidencia(D, X, encontrada),
    not conflito_evidencia(D, X).

% Nao conforme: exigido, analise completa, nao encontrada e SEM conflito
nao_conforme(D) :-
    exige(D, X),
    estado_analise(D, completa),
    evidencia(D, X, nao_encontrada),
    not conflito_evidencia(D, X).

% Indeterminado: analise ainda incompleta
indeterminado(D, X) :-
    exige(D, X),
    estado_analise(D, incompleta).

% Indeterminado: evidencia explicitamente desconhecida
indeterminado(D, X) :-
    exige(D, X),
    evidencia(D, X, desconhecida).
```

- **`src/demo.pl`**: Contém a mesma base acompanhada de comentários explicativos e das queries `?-` no final do arquivo, permitindo execução direta em um arquivo único.

### 5.4. `tests/` — Consultas de Teste Isoladas

Cada arquivo na pasta `tests/` contém apenas uma consulta lógica direta. Quando rodado via `main.py`, ele é combinado com a base `src/tlogical.pl`:

- **`t1_atendido.pl`**:
  ```prolog
  ?- requisito_atendido(t1, licenca_ambiental).
  ```
  *Verifica se a instância `t1` satisfaz o requisito.*
- **`t2_nao_conforme.pl`**:
  ```prolog
  ?- nao_conforme(t2).
  ```
  *Verifica se a instância `t2` resulta em não conformidade.*
- **`t3_indeterminado.pl`**:
  ```prolog
  ?- indeterminado(t3, licenca_ambiental).
  ```
  *Verifica se a análise incompleta da instância `t3` resulta em indeterminação.*
- **`t4_conflito.pl`**:
  ```prolog
  ?- conflito_evidencia(t4, licenca_ambiental).
  ```
  *Verifica a detecção do conflito de evidências na instância `t4`.*

### 5.5. `teste.pl` — Exemplo de Raciocínio com Aves e Negação

Arquivo didático na raiz do projeto demonstrando o comportamento clássico de exceções com negação por falha em s(CASP):

```prolog
:- use_module(library(scasp)).

ave(pinguim).
ave(avestruz).
ave(gaivota).
ave(papagaio).

nao_voa(pinguim).
nao_voa(avestruz).

corre(X) :-
    ave(X),
    nao_voa(X).

?- q(X).

q(X) :- corre(X).
```

Ao executar `python3 main.py teste.pl --no-base -s0`, o s(CASP) retorna os dois modelos estáveis correspondentes (`X = pinguim` e `X = avestruz`).

### 5.6. `results/` — Diretório de Resultados e Auditoria

- **`suite_summary.txt`**: Tabela gerada pelo comando `python3 main.py test` com status de cada teste, duração e arquivo de saída.
- **`*_result.txt` e `*_<timestamp>.txt`**: Conteúdo completo da saída do s(CASP), parâmetros usados e o modelo estável obtido.

---

## 6. Guia Prático de Execução

### 6.1. Execução de uma Consulta Individual

Execute uma consulta apontando para um arquivo em `tests/`:

```bash
python3 main.py tests/t1_atendido.pl -s0
```

*(O `main.py` injeta `src/tlogical.pl` automaticamente)*

### 6.2. Execução de Toda a Suíte de Testes (`test`)

Para rodar todos os testes de uma só vez:

```bash
python3 main.py test
```

Saída:

```text
=================================================================
Executando Suite de Testes (5 testes encontrados)
Base logica: src/tlogical.pl
=================================================================

-------------------------------------------------------------
Teste: t1_atendido.pl
-------------------------------------------------------------
Resultado: SUCESSO (Modelo Encontrado) (0.046s)

-------------------------------------------------------------
Teste: t2_nao_conforme.pl
-------------------------------------------------------------
Resultado: SUCESSO (Modelo Encontrado) (0.044s)

-------------------------------------------------------------
Teste: t3_indeterminado.pl
-------------------------------------------------------------
Resultado: SUCESSO (Modelo Encontrado) (0.045s)

-------------------------------------------------------------
Teste: t4_conflito.pl
-------------------------------------------------------------
Resultado: SUCESSO (Modelo Encontrado) (0.046s)

=================================================================
Fim dos Testes: 5/5 com modelos estaveis encontrados.
Resumo salvo em: results/suite_summary.txt
=================================================================
```

### 6.3. Opções e Flags do CLI

O `main.py` suporta as seguintes opções de controle:

| Opção | Descrição |
| :--- | :--- |
| `test` | Executa todos os testes de `tests/*.pl` e gera o sumário. |
| `--base <arquivo>` | Define uma base de regras alternativa (padrão: `src/tlogical.pl`). |
| `--no-base` | Desativa a injeção da base padrão (usado em arquivos que já contêm regras). |
| `--no-save` | Não salva o resultado no diretório `results/`. |
| `-sN` ou `-n N` | Retorna no máximo `N` modelos estáveis (`-s0` retorna todos os modelos). |
| `--tree` | Exibe a árvore de justificativa (*Justification Tree*) da inferência. |
| `--human` | Formata a justificativa em formato legível de texto. |
| `--html=<arquivo>` | Gera relatório navegável em arquivo HTML interativo. |

---

## 7. Exemplo de Saída e Interpretação

Ao rodar uma consulta solicitando a árvore de prova com `--tree`:

```bash
python3 main.py tests/t1_atendido.pl -s0 --tree
```

Saída produzida:

```text
Executando: dep/scasp/scasp -s0 --tree src/tlogical.pl tests/t1_atendido.pl

% Query
?- requisito_atendido(t1, licenca_ambiental).
% ----------------------------------------------------------------------
%                         Answer 1 (0.000 sec)                          
% ----------------------------------------------------------------------
% Justification
   query <-
      requisito_atendido(t1,licenca_ambiental) <-
         exige(t1,licenca_ambiental) /\
         estado_analise(t1,completa) /\
         evidencia(t1,licenca_ambiental,encontrada) /\
         not conflito_evidencia(t1,licenca_ambiental) <-
            proved(evidencia(t1,licenca_ambiental,encontrada)) /\
            not evidencia(t1,licenca_ambiental,nao_encontrada).
% Model
{ not conflito_evidencia(t1,licenca_ambiental),
  estado_analise(t1,completa),
  exige(t1,licenca_ambiental),
  requisito_atendido(t1,licenca_ambiental),
  evidencia(t1,licenca_ambiental,encontrada),
  not evidencia(t1,licenca_ambiental,nao_encontrada)
}
true

Resultado salvo em: results/t1_atendido_20261118_171902.txt
```

### Como Ler a Resposta:

1. **Justification:** Mostra passo a passo por que a conclusão é verdadeira. Para provar `requisito_atendido(t1, licenca_ambiental)`, foram provadas as 3 premissas positivas (`exige`, `estado_analise`, `evidencia`) e demonstrado que `conflito_evidencia` não se sustenta (`not`).
2. **Model:** Apresenta o modelo estável (*Answer Set*) que torna a consulta verdadeira, incluindo as premissas afirmadas e as premissas assumidas por negação por falha (`not evidencia(..., nao_encontrada)`).
3. **true:** Indica que a consulta é satisfeita pela semântica de modelos estáveis do s(CASP).
