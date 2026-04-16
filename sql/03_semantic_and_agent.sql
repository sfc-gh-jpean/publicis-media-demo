-- ============================================================
-- Publicis Media Demo - Semantic View & Agent Setup
-- Creates semantic view and Cortex Agent
-- ============================================================

USE DATABASE PUBLICIS_MEDIA_DEMO;
USE SCHEMA MEDIA_ANALYTICS;
USE WAREHOUSE COMPUTE_WH;

-- ============================================================
-- 1. Upload semantic model to stage
-- ============================================================
CREATE STAGE IF NOT EXISTS SEMANTIC_MODELS;
-- PUT file:///path/to/repo/semantic_model/publicis_media_semantic_model.yaml @SEMANTIC_MODELS/ AUTO_COMPRESS=FALSE OVERWRITE=TRUE;

-- ============================================================
-- 2. Create Semantic View (run the DDL from sql/semantic_view_ddl.sql)
-- ============================================================
-- See sql/semantic_view_ddl.sql for the full CREATE SEMANTIC VIEW statement

-- ============================================================
-- 3. Create Cortex Agent
-- ============================================================
-- Load agent_spec.json content and create via REST API or SQL
-- See sql/agent_spec.json for the full agent specification

-- Example using SQL:
-- CREATE OR REPLACE CORTEX AGENT PUBLICIS_MEDIA_AGENT
--   SPEC = '<agent_spec_json>'
--   COMMENT = '<agent_comment>';
