"""Generador de datos sinteticos de tickets de atencion al cliente.

Simula un equipo de soporte con multiples canales, prioridades y agentes,
con tiempos de respuesta y resolucion realistas (incluyendo incumplimientos
de SLA deliberados para que el dashboard tenga algo que mostrar).
"""
import numpy as np
import pandas as pd
from datetime import timedelta

rng = np.random.default_rng(7)

N_TICKETS = 2500
AGENTS = ["Camila", "Diego", "Valeria", "Renzo", "Andrea", "Luis"]
CHANNELS = ["Chat", "Correo", "Telefono", "Redes sociales"]
PRIORITIES = ["Alta", "Media", "Baja"]
PRIORITY_PROBS = [0.15, 0.55, 0.30]
CATEGORIES = ["Facturacion", "Soporte tecnico", "Pedido/Envio", "Consulta general", "Reclamo"]

# SLA de primera respuesta por prioridad (en horas)
SLA_HOURS = {"Alta": 1, "Media": 4, "Baja": 24}

start_date = pd.Timestamp("2026-05-01")
end_date = pd.Timestamp("2026-07-10")
date_range_seconds = int((end_date - start_date).total_seconds())

rows = []
for i in range(N_TICKETS):
    opened_at = start_date + timedelta(seconds=int(rng.integers(0, date_range_seconds)))
    priority = rng.choice(PRIORITIES, p=PRIORITY_PROBS)
    agent = rng.choice(AGENTS)
    channel = rng.choice(CHANNELS, p=[0.35, 0.25, 0.20, 0.20])
    category = rng.choice(CATEGORIES)

    sla_target = SLA_HOURS[priority]
    # Los tickets de prioridad Alta tienen mayor tasa de incumplimiento --
    # patron real observado en muchos equipos de soporte: la prioridad alta
    # implica mayor presion y complejidad, no necesariamente mejor atencion.
    compliance_prob = {"Alta": 0.62, "Media": 0.82, "Baja": 0.88}[priority]
    if rng.random() < compliance_prob:
        response_hours = rng.uniform(0.05, sla_target * 0.9)
    else:
        response_hours = rng.uniform(sla_target * 1.05, sla_target * 4)
    first_response_at = opened_at + timedelta(hours=float(response_hours))

    resolution_hours = response_hours + rng.gamma(shape=2.0, scale=sla_target * 0.8)
    resolved_at = opened_at + timedelta(hours=float(resolution_hours))

    satisfaction = None
    if rng.random() < 0.7:  # no todos los tickets tienen encuesta respondida
        base = 5.0 if response_hours <= sla_target else 3.0
        satisfaction = int(np.clip(rng.normal(base, 1.1), 1, 5))

    rows.append({
        "ticket_id": f"TCK-{10000+i}",
        "opened_at": opened_at,
        "priority": priority,
        "channel": channel,
        "category": category,
        "agent": agent,
        "sla_target_hours": sla_target,
        "first_response_at": first_response_at,
        "resolved_at": resolved_at,
        "response_hours": round(response_hours, 2),
        "resolution_hours": round(resolution_hours, 2),
        "satisfaction_score": satisfaction,
    })

df = pd.DataFrame(rows).sort_values("opened_at").reset_index(drop=True)
df["sla_met"] = df["response_hours"] <= df["sla_target_hours"]
df.to_csv("data/tickets.csv", index=False)
print(f"Generados {len(df)} tickets")
print(f"Cumplimiento SLA global: {df['sla_met'].mean():.1%}")
print(df.groupby("priority")["sla_met"].mean())
