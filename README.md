# Dashboard de KPIs y SLA — Atención al Cliente
<img width="804" height="753" alt="kpisla" src="https://github.com/user-attachments/assets/ea4343ec-ac1a-40f4-bd56-bb151024d7f5" />

Dashboard de indicadores (KPIs) y niveles de servicio (SLA) para un equipo de atención al cliente, construido en Excel con tablas dinámicas de fórmulas (no valores fijos), gráficos y formato condicional — más las consultas SQL equivalentes que calcularían los mismos indicadores directamente desde una base de datos.

## Por qué este proyecto

Mis proyectos anteriores de portafolio (clasificación, regresión, NLP, detección de fraude) demuestran Python y machine learning, pero no cubren directamente lo que pide la mayoría de vacantes de Analista de Datos Jr. en el día a día: **Excel avanzado, dashboards de KPIs/SLA y SQL**. Este proyecto está diseñado explícitamente para cerrar ese gap, con datos de un dominio que conozco de primera mano (atención al cliente, por mi experiencia en KIKAS STORE).

## Fuente de datos

Dataset sintético de 2,500 tickets de soporte (`data/tickets.csv`), generado con `scripts/generate_tickets.py`: canal (chat, correo, teléfono, redes sociales), prioridad, categoría, agente asignado, tiempos de primera respuesta y resolución, y encuesta de satisfacción (70% de los tickets tiene encuesta respondida, como en un caso real).

El generador incluye una tasa de incumplimiento de SLA deliberadamente distinta por prioridad (Alta 62% de probabilidad de cumplir, Media 82%, Baja 88%), para simular un problema realista que el dashboard debe hacer visible — no un dataset artificialmente perfecto.

## Hallazgos principales (calculados por las fórmulas del Excel)

- **Cumplimiento de SLA global: 80.3%**, pero con una brecha fuerte por prioridad:

| Prioridad | Total tickets | % Cumplimiento SLA |
|---|---|---|
| **Alta** | 415 | **59.8%** |
| Media | 1,302 | 81.5% |
| Baja | 783 | 89.1% |

- **Hallazgo clave**: los tickets de prioridad Alta —los que más deberían cumplir el SLA— son los que peor lo cumplen. La tendencia semanal (hoja Dashboard) muestra que esto es consistente durante las 10 semanas del periodo, entre 48.6% y 67.9% cada semana — no es un pico puntual, es un problema estructural de capacidad o de proceso, no un evento aislado.
- Las combinaciones con peor cumplimiento son categorías técnicas/complejas en prioridad Alta (Soporte técnico 52.4%, Consulta general 53.2%), sugiriendo que el cuello de botella es la complejidad de resolución, no solo el volumen.
- El desempeño por agente varía entre 76.6% y 82.7% de cumplimiento — una brecha de ~6 puntos que podría cerrarse con coaching dirigido a los agentes con menor cumplimiento.

## Qué contiene el Excel (`kpi_sla_dashboard.xlsx`)

- **Hoja "Datos"**: las 2,500 filas crudas, sin transformar.
- **Hoja "Dashboard"**: 5 tarjetas de KPI, 5 tablas y 3 gráficos — **todo con fórmulas de Excel** (`COUNTIF`, `COUNTIFS`, `AVERAGEIFS`) que leen directamente de la hoja Datos. Si reemplazas los datos crudos, el dashboard se recalcula solo, sin tocar una sola fórmula.
- Formato condicional tipo semáforo (rojo/amarillo/verde) sobre el % de cumplimiento de SLA por prioridad.
- Verificado con recálculo completo (LibreOffice): 80 fórmulas, 0 errores.

## SQL equivalente

`sql/queries.sql` contiene las mismas 6 consultas que calculan los KPIs de arriba, escritas para una base de datos relacional (sintaxis PostgreSQL/Snowflake): cumplimiento por prioridad, tendencia semanal, tiempos por canal, ranking de agentes (con `RANK() OVER`), antigüedad de backlog, y cruce categoría × prioridad. Están documentadas con el razonamiento de negocio detrás de cada una, no solo el código.

## Herramientas

Excel (openpyxl para generación programática), SQL, Python/pandas (generación de datos).

## Cómo reproducirlo

```bash
pip install -r requirements.txt
python scripts/generate_tickets.py   # regenera data/tickets.csv
python scripts/build_workbook.py     # reconstruye kpi_sla_dashboard.xlsx
```

## Limitaciones

- Los datos son sintéticos, generados con distribuciones controladas para ilustrar el enfoque metodológico — no son tickets reales de un banco o empresa.
- Las consultas SQL no se ejecutaron contra una base de datos real (no había una disponible para este proyecto); se verificaron replicando la misma lógica en pandas contra el CSV y comparando resultados con las fórmulas de Excel, que coinciden exactamente.
- El dashboard no incluye Power BI, Power Apps ni Power Automate (herramientas que menciona la vacante que motivó este proyecto) — estoy completando certificaciones de Google Cloud/Productividad como siguiente paso para cubrir esa brecha específica.
