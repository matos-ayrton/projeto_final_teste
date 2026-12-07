# ⚽ LigaManager — Sistema de Gerenciamento e Simulação de Campeonatos de Futebol

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Pytest](https://img.shields.io/badge/Pytest-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white)
![JSON](https://img.shields.io/badge/JSON-000000?style=for-the-badge&logo=json&logoColor=white)

## 📖 Sobre o projeto

O **LigaManager** é um sistema desenvolvido para o gerenciamento e a simulação de campeonatos de futebol disputados no formato de pontos corridos.

O sistema permite gerenciar equipes, organizar competições, gerar confrontos, registrar resultados, calcular classificações e analisar cenários hipotéticos, além de possibilitar a importação de resultados provenientes de uma API simulada.

O projeto foi desenvolvido no contexto da disciplina de **Teste de Software**, do curso de Engenharia de Computação do Instituto Federal da Paraíba (IFPB), com o objetivo de aplicar conceitos de testes unitários e de integração em um sistema funcional.

## 🎯 Funcionalidades

| ID | Funcionalidade | Descrição |
|---|---|---|
| RF01 | Gerenciamento de equipes | Cadastro, consulta, atualização e remoção de equipes. |
| RF02 | Gerenciamento de campeonatos | Criação e configuração de competições e inscrição de equipes. |
| RF03 | Geração de partidas | Geração automática de confrontos em turno único ou turno e returno. |
| RF04 | Gerenciamento de resultados | Registro e correção de placares e cartões. |
| RF05 | Geração da classificação | Cálculo de estatísticas e aplicação dos critérios de desempate. |
| RF06 | Simulação de resultados | Análise de cenários hipotéticos sem modificar os resultados oficiais. |
| RF07 | Importação de resultados | Incorporação de resultados provenientes de uma API simulada. |

## 🛠️ Tecnologias utilizadas

- **Python:** linguagem utilizada no desenvolvimento do sistema.
- **Pytest:** framework para implementação e execução dos testes automatizados.
- **Unittest.mock:** simulação do comportamento de dependências durante os testes.
- **JSON:** armazenamento e persistência das informações.
- **CLI:** interface de interação com o usuário por meio do terminal.
- **Git e GitHub:** versionamento e gerenciamento do código-fonte.

## 📂 Estrutura do projeto

```text
projeto_final_teste/
│
├── dados/
│   ├── equipes.json
│   ├── campeonatos.json
│   ├── partidas.json
│   └── resultados_externos.json
│
├── integracoes/
│   └── api_resultados.py
│
├── modelos/
│   ├── equipe.py
│   ├── campeonato.py
│   ├── partida.py
│   └── estatisticas.py
│
├── repositorios/
│   └── repositorio_json.py
│
├── servicos/
│   ├── gerenciador_equipes.py
│   ├── gerenciador_campeonatos.py
│   ├── gerenciador_partidas.py
│   ├── classificacao.py
│   ├── simulador.py
│   └── importador_resultados.py
│
├── testes/
│   ├── test_partida.py
│   ├── test_estatisticas.py
│   ├── test_integracao_classificacao.py
│   └── test_integracao_importacao.py
│
├── main.py
└── README.md
```

## 🏗️ Arquitetura do sistema

O sistema foi desenvolvido utilizando orientação a objetos e separação de responsabilidades, visando facilitar a manutenção, a organização e a testabilidade do código.

| Componente | Responsabilidade |
|---|---|
| Dados | Armazenamento das informações em arquivos JSON. |
| Integrações | Comunicação com a fonte externa simulada de resultados. |
| Modelos | Representação das entidades, seus atributos, comportamentos e validações. |
| Repositórios | Centralização das operações de leitura e escrita dos dados. |
| Serviços | Coordenação das funcionalidades e operações do sistema. |
| Testes | Verificação automatizada dos comportamentos esperados. |
| main.py | Interface de interação com o usuário e ponto de entrada da aplicação. |

## 📋 Regras de negócio

O gerenciamento dos campeonatos considera as seguintes regras:

- Vitória: 3 pontos.
- Empate: 1 ponto.
- Derrota: 0 pontos.
- Gols e quantidades de cartões devem ser números inteiros não negativos.
- Resultados oficiais não devem ser contabilizados mais de uma vez.
- A correção de resultados deve substituir os dados anteriormente registrados.
- Resultados simulados não devem modificar os dados oficiais.
- A importação deve preservar a integridade dos dados diante de informações inválidas ou falhas na integração.

A classificação considera critérios como pontuação, número de vitórias, saldo de gols, gols marcados, confronto direto quando aplicável e quantidade de cartões vermelhos e amarelos.

## 🚀 Instalação e execução

### Pré-requisitos

- Python 3
- Git
- Pip

### 1. Clonar o repositório

```bash
git clone https://github.com/matos-ayrton/projeto_final_teste.git
cd projeto_final_teste
```

### 2. Criar um ambiente virtual (opcional)

```bash
python -m venv .venv
```

**Windows (PowerShell):**

```powershell
.\.venv\Scripts\Activate.ps1
```

**Linux:**

```bash
source .venv/bin/activate
```

### 3. Instalar a dependência de testes

```bash
python -m pip install pytest
```

### 4. Executar o sistema

```bash
python main.py
```

A interação com o sistema ocorre por meio dos menus disponibilizados no terminal.

## 🧪 Testes de software

Foram selecionadas três funcionalidades para a implementação dos testes automatizados, considerando sua relevância para o funcionamento e a confiabilidade do sistema.

| Requisito | Funcionalidade | Justificativa |
|---|---|---|
| RF04 | Gerenciamento de resultados | Validação das entradas e integridade dos dados. |
| RF05 | Geração da classificação | Verificação dos cálculos e das regras de negócio. |
| RF07 | Importação de resultados | Integração entre componentes e tratamento de falhas. |

### Cenários e casos de teste

#### CNT01 — Gerenciamento de resultados

| Caso | Descrição | Tipo | Execuções |
|---|---|---|---:|
| CT01 | Registro de resultado válido | Unitário | 1 |
| CT02 | Registro de resultado inválido | Unitário | 9 |
| CT03 | Registro de resultado duplicado | Unitário | 1 |
| CT04 | Correção de resultado | Unitário | 1 |

#### CNT02 — Geração da classificação

| Caso | Descrição | Tipo | Execuções |
|---|---|---|---:|
| CT05 | Cálculo da pontuação | Unitário | 6 |
| CT06 | Cálculo do saldo de gols e aproveitamento | Unitário | 6 |
| CT07 | Registro de resultado e atualização da classificação | Integração | 1 |
| CT08 | Correção de resultado e recálculo da classificação | Integração | 1 |

#### CNT03 — Importação de resultados

| Caso | Descrição | Tipo | Execuções |
|---|---|---|---:|
| CT09 | Importação de resultados válidos | Integração | 1 |
| CT10 | Falha na API e preservação dos dados | Integração | 1 |
| CT11 | Importação parcialmente inválida | Integração | 1 |
| CT12 | Importação duplicada | Integração | 1 |

### Técnicas e recursos utilizados

- **Testes unitários:** verificação isolada dos comportamentos das classes Partida e Estatisticas.
- **Testes de integração:** verificação do funcionamento conjunto dos componentes responsáveis pelos resultados, classificação, persistência e importação.
- **Fixtures:** preparação e reutilização dos ambientes de teste.
- **Parametrização:** execução de uma mesma função de teste com diferentes conjuntos de entradas.
- **Mocks:** substituição temporária do método de consulta da API para simular diferentes respostas e condições de falha.
- **Asserções:** comparação entre os comportamentos observados e esperados.
- **Verificação de exceções:** validação da rejeição de operações inválidas.
- **Arquivos temporários:** isolamento dos dados utilizados durante os testes.

### Executando os testes

**Executar todos os testes:**

```bash
python -m pytest testes/ -v
```

**Executar apenas os testes unitários:**

```bash
python -m pytest testes/test_partida.py testes/test_estatisticas.py -v
```

**Executar apenas os testes de integração:**

```bash
python -m pytest testes/test_integracao_classificacao.py testes/test_integracao_importacao.py -v
```

## 📊 Resultados dos testes

| Tipo de teste | Casos definidos | Execuções | Aprovados |
|---|---:|---:|---:|
| Unitários | 6 | 24 | 24 |
| Integração | 6 | 6 | 6 |
| **Total** | **12** | **30** | **30** |

![Testes](https://img.shields.io/badge/Testes-30%2F30%20aprovados-brightgreen)
![Aprovação](https://img.shields.io/badge/Aprovação-100%25-brightgreen)

Na execução registrada durante o desenvolvimento do projeto, todos os 30 testes foram aprovados.

A diferença entre os 12 casos definidos e as 30 execuções ocorre devido à utilização da parametrização nos testes unitários CT02, CT05 e CT06.

Os resultados demonstram a conformidade do sistema com os comportamentos avaliados, não representando uma garantia de ausência de defeitos ou de cobertura integral do código-fonte.

## 🔌 Integração com a API simulada

A importação de resultados utiliza uma API simulada que consulta o arquivo `dados/resultados_externos.json`.

Exemplo de resultado externo:

```json
[
    {
        "id_campeonato": 1,
        "id_partida": 5,
        "gols_mandante": 2,
        "gols_visitante": 1,
        "amarelos_mandante": 3,
        "amarelos_visitante": 2,
        "vermelhos_mandante": 0,
        "vermelhos_visitante": 0
    }
]
```

Os identificadores devem corresponder a um campeonato e a uma partida existentes no sistema.

Durante os testes de integração, o método de consulta da API é substituído por um mock, permitindo avaliar situações de sucesso, indisponibilidade, dados inválidos e duplicidade.

A API simulada não depende de uma conexão com a internet.

## 🎓 Contexto acadêmico

**Instituição:** Instituto Federal da Paraíba — IFPB

**Curso:** Engenharia de Computação

**Disciplina:** Teste de Software

**Professor:** Breno Romero

**Período:** 2026.2

Projeto desenvolvido com finalidade acadêmica, visando a aplicação prática dos conceitos de desenvolvimento, validação e teste de software.
