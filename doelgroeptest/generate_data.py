"""
Synthetische data voor "Doelgroeptest: wie benaderen we, en werkte het?"
Alle data is verzonnen.

Output (map ./data):
  customers.csv         -> 30.000 klanten
  campaign_results.csv  -> uitkomsten van de geselecteerde doelgroep
  expected_numbers.txt  -> controlegetallen voor de SQL

Let op: het effect van variant A is hier zelf ingebouwd (koopkans +8 procentpunt),
variant B doet niets. De test laat dus zien of de meetmethode dat terugvindt.

Gebruik:  python generate_data.py   (nodig: numpy, pandas)
"""
import os
import numpy as np
import pandas as pd

SEED = 42
N = 30_000
rng = np.random.default_rng(SEED)
os.makedirs("data", exist_ok=True)

# ---------- 1. Klanten ----------
customer_id = np.arange(100_000, 100_000 + N)
consent = rng.random(N) < 0.96

orders_12m = rng.poisson(2.0, N)
days_since_last_order = np.where(
    orders_12m > 0,
    np.clip(rng.gamma(2.0, 45, N), 1, 364).astype(int),
    rng.integers(200, 720, N),
)
customer_value_decile = np.clip(
    np.round(2 + orders_12m * 1.0 + rng.normal(0, 2.2, N)), 1, 10
).astype(int)
gift_affinity_score = np.clip(rng.beta(2.0, 2.6, N), 0, 1).round(3)
pre_sessions_30d = rng.poisson(2.0 + 3.0 * gift_affinity_score, N)
other_comms_7d = rng.poisson(1.2, N)

has_email = rng.random(N) < 0.90
email_open_rate = np.where(has_email, np.clip(rng.beta(2.6, 4.4, N), 0, 1), 0).round(3)
email_click_rate = np.where(has_email, np.clip(rng.beta(1.2, 18.0, N), 0, 1), 0).round(3)

customers = pd.DataFrame({
    "customer_id": customer_id,
    "consent": consent.astype(int),
    "orders_12m": orders_12m,
    "days_since_last_order": days_since_last_order,
    "customer_value_decile": customer_value_decile,
    "gift_affinity_score": gift_affinity_score,
    "pre_sessions_30d": pre_sessions_30d,
    "other_comms_7d": other_comms_7d,
    "has_email": has_email.astype(int),
    "email_open_rate": email_open_rate,
    "email_click_rate": email_click_rate,
})
customers.to_csv("data/customers.csv", index=False)

# ---------- 2. Doelgroeplogica (spiegel van de SQL, dient als controle) ----------
c = customers
gated = (
    (c.consent == 1) & (c.other_comms_7d <= 3)
    & (
        ((c.has_email == 1) & ((c.email_open_rate >= 0.30) | (c.email_click_rate >= 0.05)))
        | ((c.has_email == 0) & (c.pre_sessions_30d >= 3))
    )
)
sales = gated & (c.orders_12m >= 1) & (c.days_since_last_order <= 120) & (c.customer_value_decile >= 6)
inspiration = (
    gated & ~sales & (c.gift_affinity_score >= 0.6) & (c.pre_sessions_30d >= 3)
    & ((c.orders_12m <= 1) | (c.days_since_last_order > 120))
)
segment = np.where(sales, "Sales", np.where(inspiration, "Inspiration", ""))
aud = c[segment != ""].copy()
aud["segment"] = segment[segment != ""]

# ---------- 3. Stabiele holdout (hash op customer_id) ----------
def holdout_flag(cid):
    return ((cid.astype("int64") * 2654435761) % 4294967296) % 10 == 0

aud["is_holdout"] = holdout_flag(aud.customer_id.values)
contacted = ~aud.is_holdout
variant = np.where(rng.random(len(aud)) < 0.5, "A", "B")
aud["group"] = np.where(aud.is_holdout, "holdout", variant)

# ---------- 4. Uitkomsten: omzet in 28 dagen, met ingebouwd effect ----------
# Koopkans hangt af van klantwaarde. A verhoogt de koopkans met 8 procentpunt, B doet niets.
n = len(aud)
p = 0.10 + 0.02 * aud.customer_value_decile + 0.08 * (aud.segment == "Sales")
p = p + np.where(aud.group == "A", 0.08, 0.0)
buys = rng.random(n) < np.clip(p, 0, 0.9)
order_value = np.clip(rng.lognormal(3.4, 0.30, n), 8, 250)
aud["revenue_28d"] = np.where(buys, order_value, 0).round(2)

aud[["customer_id", "group", "revenue_28d"]].to_csv("data/campaign_results.csv", index=False)

# ---------- 5. Controlegetallen ----------
def diff_ci(t, h):
    d = t.mean() - h.mean()
    se = np.sqrt(t.var(ddof=1) / len(t) + h.var(ddof=1) / len(h))
    return d, d - 1.96 * se, d + 1.96 * se

h = aud.loc[aud.group == "holdout", "revenue_28d"]
a = aud.loc[aud.group == "A", "revenue_28d"]
b = aud.loc[aud.group == "B", "revenue_28d"]
lines = [
    f"Consent: {int(c.consent.sum())}",
    f"Geselecteerd: {len(aud)}  (Sales {sales.sum()}, Inspiration {inspiration.sum()})",
    f"Aandeel van consent: {len(aud) / c.consent.sum():.1%}   (plafond 30%: {int(0.3 * c.consent.sum())})",
    f"Holdout: {len(h)}   A: {len(a)}   B: {len(b)}",
    "A vs holdout:  %+.2f  (%.2f tot %.2f)" % diff_ci(a, h),
    "B vs holdout:  %+.2f  (%.2f tot %.2f)" % diff_ci(b, h),
    "A vs B:        %+.2f  (%.2f tot %.2f)" % diff_ci(a, b),
]
open("data/expected_numbers.txt", "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
