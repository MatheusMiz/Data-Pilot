# DataPilot

O DataPilot é um painel de vendas desenvolvido em Python. Ele organiza dados de pedidos, calcula indicadores e permite consultar esses resultados em português por meio de um assistente conectado a um modelo de linguagem. As respostas usam métricas calculadas pelo próprio projeto.

## O que o projeto faz

- Inspeciona e prepara os dados de vendas com pandas.
- Calcula receita total, pedidos concluídos, total de pedidos, produtos vendidos, clientes únicos, ticket médio, taxa de cancelamento e receita mensal.
- Exibe indicadores e evolução mensal em um painel interativo, com navegação lateral e filtro por categoria.
- Permite fazer perguntas sobre as métricas em linguagem natural, respeitando o filtro selecionado.

## Tecnologias

- Python e pandas: preparação e análise dos dados.
- Streamlit: interface do painel, navegação lateral, filtros e chat.
- Plotly Express: gráfico interativo de receita mensal.
- OpenRouter: acesso ao modelo de IA configurado pelo projeto.

## Estrutura do projeto

    .
    ├── data/
    │   └── sales.csv                 # Dados originais
    ├── data_processed/
    │   └── sales_clean.csv           # Dados tratados para o painel
    ├── src/
    │   ├── app.py                    # Interface Streamlit, visualizações e chat
    │   ├── llm.py                    # Integração com OpenRouter e contexto do chat
    │   ├── metrics.py                # Cálculo das métricas de vendas
    │   └── preprocess.py             # Limpeza, tratamento e geração do CSV final
    ├── main.py                       # Ponto de entrada do aplicativo
    ├── .env.example                  # Exemplo de configuração da IA
    └── .gitignore                    # Arquivos ignorados pelo Git (inclui .env)

## Como executar

1. Crie e ative um ambiente virtual.
2. Instale as dependências do projeto (`pandas`, `plotly`, `streamlit`, `python-dotenv` e `openrouter`).
3. Copie `.env.example` para `.env` e configure `OPENROUTER_API_KEY`. O arquivo `.env` é ignorado pelo Git.
4. Prepare o CSV tratado, executando a partir da pasta raiz do projeto:

       python -m src.preprocess

5. Inicie o painel:

       streamlit run main.py

Também é possível iniciar com `streamlit run src/app.py`.

## Configuração da IA

O projeto usa o serviço OpenRouter. A chave é lida da variável `OPENROUTER_API_KEY`. O modelo pode ser escolhido em `OPENROUTER_MODEL`; se essa variável não estiver definida, `src/llm.py` usa `openrouter/free` como padrão. O valor definido no `.env` tem precedência sobre esse padrão.

A função `build_data_context` prepara as métricas e os dados mensais. A função `ask_openrouter` envia esse contexto junto da pergunta. Há também em `src/llm.py` uma implementação de chamadas de ferramentas (`run_agent` e `execute_tool`), que executa métricas do próprio projeto.
