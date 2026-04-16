# Publicis Media Demo

Snowflake-powered media analytics demo for Publicis Media, featuring campaign performance analysis, audience insights, revenue attribution, and an AI-powered conversational agent built on Cortex.

## Architecture

```
                    +---------------------------+
                    |    Snowflake Intelligence  |
                    |    (Cortex Agent)          |
                    +--------+------------------+
                             |
                +------------+------------+
                |                         |
        +-------v-------+       +--------v--------+
        | Cortex Analyst |       | Cortex Search   |
        | (Semantic View)|       | (future)        |
        +-------+-------+       +-----------------+
                |
        +-------v-------+
        |   9 Tables    |
        |   3 Views     |
        +---------------+
```

## Components

| Component | Description |
|---|---|
| **Database** | `PUBLICIS_MEDIA_DEMO.MEDIA_ANALYTICS` |
| **Tables** | 9 tables: CLIENTS, CAMPAIGNS, MEDIA_PLACEMENTS, DAILY_PERFORMANCE, ATTRIBUTION_DATA, AUDIENCE_INSIGHTS, CREATIVE_ASSETS, PROGRAMMATIC_BIDDING, REVENUE_IMPACT |
| **Views** | 3 views: VW_CAMPAIGN_PERFORMANCE, VW_CHANNEL_PERFORMANCE, VW_CLIENT_PERFORMANCE |
| **Semantic Model** | YAML-based model for Cortex Analyst (`semantic_model/`) |
| **Semantic View** | `PUBLICIS_SEMANTIC_VIEW` — DDL in `sql/semantic_view_ddl.sql` |
| **Cortex Agent** | JSON spec in `sql/agent_spec.json` |
| **Streamlit App** | Campaign reporting dashboard (`streamlit/`) |

## Deployment

### Prerequisites
- Snowflake account with `ACCOUNTADMIN` role
- Warehouse (default: `COMPUTE_WH`)

### Step-by-step

```bash
# 1. Clone this repo
git clone https://snow.gitlab-dedicated.com/snowflakecorp/SE/demos/publicis-media-demo.git
cd publicis-media-demo

# 2. Run setup script (creates DB, schema, tables, views)
snowsql -f sql/01_setup.sql

# 3. Upload data to stage and load
snowsql -q "USE DATABASE PUBLICIS_MEDIA_DEMO; USE SCHEMA MEDIA_ANALYTICS; CREATE OR REPLACE STAGE DEMO_DATA_STAGE;"
snowsql -q "PUT file://$(pwd)/data/* @PUBLICIS_MEDIA_DEMO.MEDIA_ANALYTICS.DEMO_DATA_STAGE/ AUTO_COMPRESS=FALSE OVERWRITE=TRUE;"
snowsql -f sql/02_load_data.sql

# 4. Upload semantic model and create semantic view
snowsql -q "PUT file://$(pwd)/semantic_model/publicis_media_semantic_model.yaml @PUBLICIS_MEDIA_DEMO.MEDIA_ANALYTICS.SEMANTIC_MODELS/ AUTO_COMPRESS=FALSE OVERWRITE=TRUE;"
snowsql -f sql/semantic_view_ddl.sql

# 5. Create Cortex Agent (via Snowflake UI or REST API using sql/agent_spec.json)

# 6. Deploy Streamlit app
#    Upload streamlit/ files to a Snowflake stage or use Snowsight UI
```

## Data Model

### Tables

| Table | Rows (approx) | Description |
|---|---|---|
| CLIENTS | 20 | Client accounts and contracts |
| CAMPAIGNS | 150 | Advertising campaigns |
| MEDIA_PLACEMENTS | 1,000 | Placements across channels/platforms |
| DAILY_PERFORMANCE | 50,000 | Daily metrics per placement |
| ATTRIBUTION_DATA | 5,000 | Multi-touch attribution |
| AUDIENCE_INSIGHTS | 1,500 | Demographic/behavioral audience data |
| CREATIVE_ASSETS | 2,000 | Creative asset metadata |
| PROGRAMMATIC_BIDDING | 10,000 | Real-time bidding data |
| REVENUE_IMPACT | 3,000 | Revenue attribution |

### Key Relationships

```
CLIENTS --1:N--> CAMPAIGNS --1:N--> MEDIA_PLACEMENTS --1:N--> DAILY_PERFORMANCE
                          |
                          +--1:N--> REVENUE_IMPACT
```

## Sample Questions (for Cortex Agent)

- What are the top performing campaigns by ROAS?
- Show me campaign performance by media channel
- Which clients have the highest conversion rates?
- What is the average CTR across all social media campaigns?
- What is the total campaign spend for Starcom compared to other agency brands?

## Files

```
.
├── README.md
├── data/                          # CSV data files (some gzipped)
│   ├── clients.csv
│   ├── campaigns.csv
│   ├── media_placements.csv
│   ├── daily_performance.csv.gz
│   ├── attribution_data.csv.gz
│   ├── audience_insights.csv
│   ├── creative_assets.csv
│   ├── programmatic_bidding.csv.gz
│   └── revenue_impact.csv
├── semantic_model/
│   └── publicis_media_semantic_model.yaml
├── sql/
│   ├── 01_setup.sql               # DB, schema, tables, views
│   ├── 02_load_data.sql            # Stage + COPY INTO
│   ├── 03_semantic_and_agent.sql   # Semantic view & agent notes
│   ├── semantic_view_ddl.sql       # Full CREATE SEMANTIC VIEW
│   ├── agent_spec.json             # Cortex Agent specification
│   └── agent_comment.txt           # Agent description
└── streamlit/
    ├── streamlit_app.py            # Campaign reporting dashboard
    └── environment.yml             # Conda environment
```
