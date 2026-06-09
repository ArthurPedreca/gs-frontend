<div align="center">

# 🔥 BRASA
### Brasil Resiliente: Alerta e Situação Ambiental

**Central de inteligência para eventos climáticos extremos** — do panorama nacional ao foco individual, até a decisão operacional.

`Front-end e Mobile Development em Sistemas de IA` · **Global Solution 2026/1**

Streamlit · Plotly · scikit-learn · Matplotlib · pandas

</div>

---

## 1. O problema

Queimadas, secas prolongadas, ondas de calor e enchentes deixaram de ser exceção. Em **2025**, desastres associados a eventos climáticos extremos atingiram **mais de 336 mil pessoas no Brasil**, com prejuízos de **R$ 3,9 bilhões**; o país enfrentou **7 ondas de calor** e, em novembro, **8 unidades federativas tiveram 100% do território sob seca** (CE, DF, GO, MG, PI, RJ, SP e TO). Só de janeiro a setembro foram **~75,7 mil focos de calor** e **453 mil km² queimados**, com **Cerrado e Caatinga concentrando 71%** da área — sendo a Caatinga o único bioma que *cresceu* em fogo (+44%).

O gargalo raramente é a falta de dados: satélites do INPE, a rede da ANA e as estações de qualidade do ar geram volumes massivos diariamente. O gargalo é **transformar esse volume em decisão** para um gestor **não-técnico** (Defesa Civil, prefeitura, produtor rural), em segundos e com confiabilidade.

**O BRASA resolve essa camada de interface:** reúne três fontes climáticas + um modelo de IA num único painel que conduz o usuário do *panorama* (o que está acontecendo no país) ao *detalhe* (onde exatamente), e termina na *ação* (qual alerta emitir) — sempre com um humano no comando da decisão.

---

## 2. A solução em 5 telas (storytelling do panorama à ação)

| Aba | Papel | Destaques |
|-----|-------|-----------|
| 🧭 **Panorama** | Visão macro nacional | KPIs cruzando as 4 fontes, série de focos com anomalias, distribuição por bioma |
| 🗺️ **Queimadas** | Detalhe geográfico | **Mapa Plotly interativo** (hover + zoom), ranking de UFs, municípios críticos |
| 📊 **Análises** | Tendências | Séries de risco/FRP, rankings por UF e bioma, **heatmap Matplotlib** bioma × semana |
| 🤖 **Risco IA** | Predição | Modelo Gradient Boosting: métricas, importância de variáveis, gauge por UF |
| 🚨 **Sala de Alertas** | Decisão (Human-in-the-loop) | Insights gerados pelo sistema, **aprovados/ajustados/recusados** pelo operador |

---

## 3. Fonte de dados

Os dados são **simulados/mockados** (permitido pelo enunciado), porém com **schema idêntico** ao das fontes oficiais e **calibrados pelas estatísticas reais de 2025**. Trocar a simulação por chamadas HTTP reais exige alterar apenas a camada `providers/` — o resto do sistema não muda.

| Fonte real replicada | O que fornece | Campos/estrutura reproduzidos |
|----------------------|---------------|-------------------------------|
| **INPE / BDQueimadas** (Programa Queimadas / TerraBrasilis) | Focos de calor por satélite | `DataHora, Satelite, Estado, Municipio, Bioma, DiaSemChuva, Precipitacao, RiscoFogo, Latitude, Longitude, FRP` |
| **Monitor de Secas / ANA** | Intensidade da seca por UF | Categorias `S0`→`S4` e % do território |
| **IQAr / CONAMA 506/2024** | Qualidade do ar por cidade | Índice + faixas `Boa`→`Péssima`, MP2.5, poluente predominante |
| **INMET / Open-Meteo** (meteorologia) | Variáveis climáticas por UF | temperatura, umidade, vento, dias sem chuva |

> Calibração: distribuição de focos por bioma/UF, Pantanal em queda histórica, Cerrado/Caatinga e o arco MATOPIBA concentrando o fogo, e as 8 UFs com 100% de seca em nov/2025 estão refletidos em `src/config.py`.

---

## 4. Justificativa do framework — por que Streamlit

| Critério | Por que Streamlit atende melhor neste projeto |
|----------|----------------------------------------------|
| **Ciclo de execução/estado** | `st.session_state` para filtros e decisões; `@st.cache_data`/`@st.cache_resource` evitam reprocessar dados e **re-treinar o modelo** a cada rerun |
| **Layout** | `st.tabs`, `st.columns` e `sidebar` nativos guiam a jornada sem CSS pesado |
| **Design para latência** | `st.status`, `st.spinner` e `st.progress` prontos para feedback de carregamento |
| **Visualização** | Integração direta com Plotly (`st.plotly_chart`) e Matplotlib (`st.pyplot`) |
| **Velocidade de entrega** | Menos boilerplate que Gradio para dashboards densos de KPIs/mapas |

Gradio é excelente para *demos de modelos*, mas para um **painel multi-tela com sidebar, abas e muitos KPIs** o Streamlit entrega a mesma robustez com menos esforço — por isso foi o escolhido.

---

## 5. Arquitetura

Código **componentizado nas camadas exigidas** — nada de arquivo monolítico. O `app.py` é apenas um orquestrador fino.

```
gs-frontend/
├── app.py                      # entry-point: orquestra estado, latência, abas
├── requirements.txt
├── pytest.ini · conftest.py
├── .streamlit/config.toml      # tema do design system
├── assets/logo.svg
├── src/
│   ├── config.py               # domínio + cores semânticas + calibração 2025
│   ├── providers/              # ACESSO A DADOS (schema das fontes reais)
│   │   ├── fire_provider.py        # INPE / BDQueimadas
│   │   ├── drought_provider.py     # Monitor de Secas / ANA
│   │   ├── air_quality_provider.py # IQAr / CONAMA 506/24
│   │   └── weather_provider.py     # meteorologia por UF
│   ├── pipelines/              # TRANSFORMAÇÃO + IA
│   │   ├── fire_pipeline.py        # filtros, agregações, KPIs
│   │   ├── risk_pipeline.py        # modelo Gradient Boosting + anomalias
│   │   └── indicators_pipeline.py  # indicadores nacionais + geração de alertas
│   ├── features/              # TELAS (uma responsabilidade cada)
│   │   ├── overview.py · fire_monitor.py · analytics.py
│   │   ├── risk_ai.py · alerts.py
│   ├── state/                # ESTADO CENTRAL
│   │   ├── session.py              # session_state, filtros, decisões
│   │   └── data_access.py          # cache_data / cache_resource
│   └── ui/                   # COMPONENTES VISUAIS REUTILIZÁVEIS
│       ├── theme.py · components.py · charts.py · sidebar.py
└── tests/                    # testes unitários (rodam sem a interface)
```

### Fluxo de dados

```mermaid
flowchart LR
    P["providers/<br/>(focos, seca, ar, clima)"] --> C["state/data_access<br/>@cache_data · @cache_resource"]
    C --> PIPE["pipelines/<br/>filtros · agregação · IA · alertas"]
    SB["ui/sidebar<br/>(filtros)"] --> STATE["state/session<br/>(session_state)"]
    STATE --> PIPE
    PIPE --> F["features/<br/>(5 telas)"]
    UICOMP["ui/ (theme · components · charts)"] --> F
    F --> U(["👤 Tomador de decisão"])
    U -- "aprova / ajusta / recusa" --> STATE
```

A camada `pipelines/` **não importa Streamlit** — pode ser executada e testada por console, provando que a arquitetura não depende do framework de interface.

---

## 6. Como cada requisito obrigatório foi atendido

| Requisito (PDF) | Onde está |
|-----------------|-----------|
| **Ciclo de execução e estado** | `@st.cache_data` (dados) e `@st.cache_resource` (modelo) em `src/state/data_access.py`; `st.session_state` em `src/state/session.py` |
| **Arquitetura em camadas** | `providers/ · pipelines/ · features/ · state/ · ui/` |
| **≥ 3 filtros interativos** | `ui/sidebar.py`: período, UF, bioma, satélite e risco mínimo (**5 filtros**) |
| **≥ 2 visualizações, ≥ 1 Plotly** | Mapa, séries, rankings, rosca e gauge em **Plotly**; heatmap em **Matplotlib** (complementar) |
| **Componentização real** | `kpi_card`, `linha_kpis`, `badge`, `legenda_criticidade`, `serie_temporal`, `barras_ranking` reutilizados em várias telas com parâmetros diferentes |
| **Layout organizado** | `st.tabs` (5 abas), `st.columns`, sidebar |
| **Design para latência** | `st.status` com etapas no boot + `st.spinner`/cache (`app.py`) |
| **Cores semânticas** | Escala única `Seguro→Emergência` em `config.py`, aplicada em mapas, KPIs, badges e gauge |
| **Human-in-the-loop** | `features/alerts.py`: operador **aprova/ajusta/recusa** alertas gerados pelo sistema |

### Diferenciais (extrapolação)
- 🤖 **Modelo de IA treinado** (Gradient Boosting) para risco de incêndio + **detecção de anomalias** (z-score).
- 🔗 **Três fontes integradas** (focos + seca + qualidade do ar) cruzadas nos indicadores e alertas.
- 🎨 **Design system próprio**: marca, logo, tipografia (Inter) e tema dark "centro de operações".
- 🧪 **Testes automatizados** das camadas `pipelines/` e `providers/` (rodam sem a UI).
- 📖 **Storytelling de dados**: abas ordenadas do panorama → detalhe → ação.

---

## 7. Instalação e execução

> Pré-requisito: **Python 3.10+** (testado em 3.12).

```bash
# 1) clonar e entrar na pasta
git clone <url-do-repositorio>
cd gs-frontend

# 2) ambiente virtual
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux/Mac:
source .venv/bin/activate

# 3) dependências
pip install -r requirements.txt

# 4) rodar o dashboard
streamlit run app.py
```

A aplicação abre em `http://localhost:8501`.

### Rodar os testes (sem abrir a interface)
```bash
pytest
```

### Rodar uma camada isolada por console (prova que a arquitetura independe da UI)
```bash
python -m src.providers.fire_provider       # amostra de focos + resumo por bioma
python -m src.pipelines.fire_pipeline        # filtros, KPIs e ranking de estados
python -m src.pipelines.risk_pipeline        # treina o modelo e imprime acurácia/AUC
python -m src.pipelines.indicators_pipeline  # indicadores nacionais + alertas
```

---

## 8. Stack

`Streamlit` · `Plotly` · `Matplotlib` · `scikit-learn` · `pandas` · `numpy` · `pytest`

---

## 9. Autoria

> Preencher antes da entrega:

- `<Integrante 1 — Vitor Soares / 566181>`
- `<Integrante 2 — Pietro  / 562407>`
- `<Integrante 3 — Arthur Pedreca / 565215>`

**Turma:** `<turma>` · **Disciplina:** Front-end e Mobile Development em Sistemas de IA · **Global Solution 2026/1**

---

## 10. Fontes e referências

- INPE — Programa Queimadas / BDQueimadas / TerraBrasilis — https://terrabrasilis.dpi.inpe.br/queimadas/portal/ · Dados abertos: https://terrabrasilis.dpi.inpe.br/queimadas/portal/dados-abertos/
- ANA — Monitor de Secas do Brasil — https://monitordesecas.ana.gov.br/
- MMA / CONAMA — Resolução 506/2024 (IQAr) — https://www.gov.br/mma/pt-br/assuntos/meio-ambiente-urbano-recursos-hidricos-qualidade-ambiental/qualidade-do-ar
- MapBiomas — Monitor do Fogo 2024/2025 — https://brasil.mapbiomas.org/
- Agência Brasil — *Desastres climáticos afetaram mais de 336 mil pessoas no país em 2025* — https://agenciabrasil.ebc.com.br/meio-ambiente/noticia/2026-02/desastres-climaticos-afetaram-mais-de-336-mil-pessoas-no-pais-em-2025
- Gov.br / MMA — *Brasil registra queda nas áreas queimadas e focos no 1º semestre de 2025* — https://www.gov.br/mma/pt-br/noticias

<div align="center">
🔥 <b>BRASA</b> — porque o dado só vira proteção quando alguém consegue decidir a tempo.
</div>
