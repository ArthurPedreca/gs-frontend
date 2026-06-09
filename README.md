# BRASA — Brasil Resiliente: Alerta e Situação Ambiental

Dashboard interativo para acompanhamento de eventos climáticos extremos no Brasil
(queimadas, seca e qualidade do ar), com um modelo de risco de incêndio.

Global Solution 2026/1 — Front-end e Mobile Development em Sistemas de IA.

## O problema

Em 2025 os desastres ligados ao clima atingiram mais de 336 mil pessoas no Brasil,
com cerca de R$ 3,9 bilhões em prejuízos. Foram ~75 mil focos de calor e mais de
450 mil km² queimados de janeiro a setembro, com Cerrado e Caatinga concentrando a
maior parte. Em novembro, 8 estados tiveram 100% do território em seca.

Dados não faltam (INPE, ANA, estações de qualidade do ar), mas eles chegam crus e
espalhados. A ideia do BRASA é juntar essas fontes num painel só e ajudar quem toma
decisão (Defesa Civil, prefeitura, produtor) a enxergar o que importa rápido: do
panorama nacional até o foco no mapa, terminando na decisão de emitir ou não um alerta.

## Telas

- **Panorama** — indicadores gerais, evolução dos focos no tempo e distribuição por bioma.
- **Queimadas** — mapa interativo dos focos, ranking de estados e municípios.
- **Análises** — tendências de risco/FRP, comparativos por UF e bioma, heatmap por semana.
- **Risco IA** — modelo de previsão de risco de incêndio, com métricas e visão por estado.
- **Sala de Alertas** — alertas sugeridos pelo sistema para o operador aprovar, ajustar ou recusar.

## Fonte de dados

Os dados são simulados (o enunciado permite), mas seguem o mesmo formato das fontes
oficiais e foram calibrados pelos números reais de 2025. Para usar dados reais, basta
trocar a camada `providers/`.

| Fonte | O que fornece |
|-------|---------------|
| INPE / BDQueimadas | focos de calor (data, satélite, estado, município, bioma, risco, lat/lon, FRP) |
| Monitor de Secas / ANA | categoria de seca por estado (S0 a S4) |
| IQAr / CONAMA 506/2024 | índice de qualidade do ar por cidade |
| Meteorologia | temperatura, umidade, vento e dias sem chuva por estado |

## Por que Streamlit

Escolhemos Streamlit por já trazer pronto o que o painel precisa: `session_state`
para guardar filtros e decisões, cache para não recarregar dados/modelo a cada
interação, e componentes de layout (abas, colunas, sidebar) e de gráficos (Plotly,
Matplotlib) sem muito esforço. Gradio seria uma opção, mas é mais voltado a demos de
modelo do que a um dashboard com várias telas.

## Arquitetura

```
gs-frontend/
├── app.py                      # ponto de entrada
├── requirements.txt
├── .streamlit/config.toml      # tema
├── assets/logo.svg
├── src/
│   ├── config.py               # constantes de domínio e cores
│   ├── providers/              # leitura dos dados
│   │   ├── fire_provider.py
│   │   ├── drought_provider.py
│   │   ├── air_quality_provider.py
│   │   └── weather_provider.py
│   ├── pipelines/              # transformação e modelo
│   │   ├── fire_pipeline.py
│   │   ├── risk_pipeline.py
│   │   └── indicators_pipeline.py
│   ├── features/              # telas
│   │   ├── overview.py
│   │   ├── fire_monitor.py
│   │   ├── analytics.py
│   │   ├── risk_ai.py
│   │   └── alerts.py
│   ├── state/                # session_state e cache
│   │   ├── session.py
│   │   └── data_access.py
│   └── ui/                   # tema, componentes e gráficos
│       ├── theme.py
│       ├── components.py
│       ├── charts.py
│       └── sidebar.py
└── tests/
```

```mermaid
flowchart LR
    P[providers] --> C[state/data_access]
    C --> PIPE[pipelines]
    SB[ui/sidebar] --> ST[state/session]
    ST --> PIPE
    PIPE --> F[features]
    UI[ui] --> F
    F --> U([usuário])
    U -- aprova/ajusta/recusa --> ST
```

## Como rodar

Pré-requisito: Python 3.10+.

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate         # Linux/Mac
pip install -r requirements.txt
streamlit run app.py
```

A aplicação abre em `http://localhost:8501`.

Testes:

```bash
pytest
```

As pipelines também rodam sozinhas, sem a interface:

```bash
python -m src.pipelines.fire_pipeline
python -m src.pipelines.risk_pipeline
python -m src.pipelines.indicators_pipeline
```

## Equipe

- Vitor Soares — 566181
- Pietro — 562407
- Arthur Pedreca — 565215

## Referências

- INPE — Programa Queimadas / BDQueimadas: https://terrabrasilis.dpi.inpe.br/queimadas/portal/
- ANA — Monitor de Secas: https://monitordesecas.ana.gov.br/
- CONAMA — Resolução 506/2024 (IQAr): https://www.gov.br/mma/pt-br/assuntos/meio-ambiente-urbano-recursos-hidricos-qualidade-ambiental/qualidade-do-ar
- MapBiomas — Monitor do Fogo: https://brasil.mapbiomas.org/
