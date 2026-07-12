-- ============================================================
-- KPIs de atencion al cliente: cumplimiento de SLA, tiempos de
-- respuesta/resolucion y desempeno por agente.
-- Escrito en sintaxis estandar SQL (compatible con PostgreSQL /
-- Snowflake); se anota donde la sintaxis podria variar por dialecto.
-- ============================================================

-- 1) Cumplimiento de SLA por prioridad
-- KPI principal: % de tickets cuya primera respuesta llego dentro
-- del SLA objetivo, desglosado por prioridad.
SELECT
    priority,
    COUNT(*) AS total_tickets,
    SUM(CASE WHEN sla_met THEN 1 ELSE 0 END) AS tickets_dentro_sla,
    ROUND(100.0 * SUM(CASE WHEN sla_met THEN 1 ELSE 0 END) / COUNT(*), 1) AS pct_cumplimiento_sla
FROM tickets
GROUP BY priority
ORDER BY
    CASE priority WHEN 'Alta' THEN 1 WHEN 'Media' THEN 2 ELSE 3 END;


-- 2) Tendencia semanal de cumplimiento de SLA
-- Para detectar si el problema de SLA en tickets 'Alta' es constante
-- o se concentra en semanas puntuales (picos de demanda).
SELECT
    DATE_TRUNC('week', opened_at) AS semana,
    priority,
    ROUND(100.0 * AVG(CASE WHEN sla_met THEN 1.0 ELSE 0.0 END), 1) AS pct_cumplimiento_sla,
    COUNT(*) AS volumen_tickets
FROM tickets
GROUP BY 1, 2
ORDER BY 1, 2;


-- 3) Tiempos promedio de respuesta y resolucion por canal
SELECT
    channel,
    COUNT(*) AS total_tickets,
    ROUND(AVG(response_hours), 2) AS horas_respuesta_prom,
    ROUND(AVG(resolution_hours), 2) AS horas_resolucion_prom
FROM tickets
GROUP BY channel
ORDER BY horas_respuesta_prom DESC;


-- 4) Desempeno por agente (leaderboard)
-- Ranking de agentes por cumplimiento de SLA y satisfaccion promedio,
-- solo considerando tickets con encuesta respondida.
SELECT
    agent,
    COUNT(*) AS tickets_atendidos,
    ROUND(100.0 * AVG(CASE WHEN sla_met THEN 1.0 ELSE 0.0 END), 1) AS pct_cumplimiento_sla,
    ROUND(AVG(satisfaction_score), 2) AS satisfaccion_promedio,
    RANK() OVER (ORDER BY AVG(CASE WHEN sla_met THEN 1.0 ELSE 0.0 END) DESC) AS ranking_sla
FROM tickets
WHERE satisfaction_score IS NOT NULL
GROUP BY agent
ORDER BY ranking_sla;


-- 5) Backlog / antiguedad de tickets abiertos
-- Simula la pregunta operativa mas comun de un supervisor: "que tan
-- viejos son los tickets que aun no se resuelven?" Usa una CTE con
-- CASE para bucketizar antiguedad.
WITH tickets_abiertos AS (
    SELECT
        ticket_id,
        priority,
        opened_at,
        EXTRACT(EPOCH FROM (CURRENT_TIMESTAMP - opened_at)) / 3600 AS horas_abierto
    FROM tickets
    WHERE resolved_at IS NULL  -- en el dataset de ejemplo todos estan resueltos;
                                -- esta query queda lista para el caso con tickets en curso
)
SELECT
    priority,
    CASE
        WHEN horas_abierto <= 24 THEN '0-24h'
        WHEN horas_abierto <= 72 THEN '24-72h'
        ELSE '72h+'
    END AS antiguedad_bucket,
    COUNT(*) AS cantidad
FROM tickets_abiertos
GROUP BY 1, 2
ORDER BY 1, 2;


-- 6) Categorias con peor cumplimiento de SLA
-- Cruce categoria x prioridad para identificar donde enfocar mejoras
-- de proceso (ej. si 'Reclamo' + 'Alta' es sistematicamente el peor).
SELECT
    category,
    priority,
    COUNT(*) AS total_tickets,
    ROUND(100.0 * AVG(CASE WHEN sla_met THEN 1.0 ELSE 0.0 END), 1) AS pct_cumplimiento_sla
FROM tickets
GROUP BY category, priority
HAVING COUNT(*) >= 10  -- evita ruido de categorias con muy pocos casos
ORDER BY pct_cumplimiento_sla ASC;
