#!/usr/bin/env python3
"""Обробка результатів BehaviorSpace для курсової роботи
«Моделювання логістичних завдань в мультиагентному середовищі NetLogo».

Читає CSV з ../delivery-model/results/ і записує таблиці та рисунок у ./output/.
Запуск:  python3 analyze.py   (з папки analysis)
"""
import os
import sys
import numpy as np
import pandas as pd
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "..", "delivery-model", "results")
OUT = os.path.join(HERE, "output")
os.makedirs(OUT, exist_ok=True)

# назви стовпців BehaviorSpace -> короткі назви
RENAME = {
    "num-couriers": "n", "order-rate": "rate", "rng-seed": "seed",
    "delivered-count": "deliv", "avg-wait": "wait_d", "avg-queue-age": "qage",
    "avg-wait-all": "wait_all", "max-wait-time": "maxw", "queue-length": "queue",
    "total-distance": "dist", "idle-percent": "idle",
}
METRICS = ["deliv", "wait_d", "qage", "wait_all", "maxw", "queue", "dist", "idle"]


def load(name):
    """Таблиця BehaviorSpace: перші 6 рядків — службові."""
    d = pd.read_csv(os.path.join(RES, name), skiprows=6)
    d.columns = [c.strip() for c in d.columns]
    return d.rename(columns=RENAME)


rules = load("rules-comparison.csv")            # fifo, nearest: 2 правила x 12 сценаріїв x 10 повторів = 240
batch = load("batch-comparison.csv")            # batch (capacity = 3): 12 x 10 = 120
cap = load("batch-capacity.csv")                # capacity 1, 2, 3, 5, 8 (c = 3, lambda = 0,20): 50
pilot = load("quick-check.csv")                 # пілотний запуск: 6

df = pd.concat([rules, batch.drop(columns="capacity")], ignore_index=True)
assert len(df) == 360, len(df)
print("Запусків: основні", len(df), "+ місткість", len(cap), "+ пілот", len(pilot),
      "=", len(df) + len(cap) + len(pilot))

# Критичне значення Стьюдента для 10 повторів (9 ступенів вільності), 95 % ДІ
T = stats.t.ppf(0.975, 9)
# Середня відстань між двома випадковими точками квадрата 33 x 33 патчі та оціночне навантаження
SIDE = 33.0
DBAR = SIDE * (np.sqrt(2) + np.log(1 + np.sqrt(2))) / 6
S = 2 * DBAR + 1                      # середня тривалість рейсу, тіки
print(f"t(0.975; 9) = {T:.3f}; d = {DBAR:.2f}; S = {S:.2f}")


def half_ci(x):
    return T * np.std(x, ddof=1) / np.sqrt(len(x))


# 1. Середні за сценаріями ± півширина 95 % ДІ
rows = []
for (rate, n, rule), g in df.groupby(["rate", "n", "rule"]):
    r = {"lambda": rate, "c": n, "rule": rule, "rho": rate * S / n}
    for m in METRICS:
        r[m] = g[m].mean()
        r[m + "_ci"] = half_ci(g[m].values)
    rows.append(r)
summary = pd.DataFrame(rows)
summary.to_csv(os.path.join(OUT, "summary_by_scenario.csv"), index=False, float_format="%.3f")

# 2. Парні різниці (однакові rng-seed => спільні випадкові числа)
piv = df.pivot_table(index=["rate", "n", "seed"], columns="rule", values=METRICS)
pairs = [("nearest", "fifo"), ("batch", "fifo"), ("batch", "nearest")]
rows = []
for (rate, n), g in piv.groupby(level=[0, 1]):
    r = {"lambda": rate, "c": n, "rho": rate * S / n}
    for a, b in pairs:
        for m in ["wait_all", "wait_d", "qage", "maxw"]:
            d = (g[m][a] - g[m][b]).values
            r[f"{m}: {a}-{b}"] = d.mean()
            r[f"{m}: {a}-{b} ci"] = half_ci(d)
            r[f"{m}: {a}-{b} signif"] = abs(d.mean()) > half_ci(d)
    rows.append(r)
paired = pd.DataFrame(rows)
paired.to_csv(os.path.join(OUT, "paired_differences.csv"), index=False, float_format="%.3f")

# 3. Вплив місткості (c = 3, lambda = 0,20)
capsum = cap.groupby("capacity")[METRICS].mean()
for m in ["wait_all", "maxw", "deliv", "dist"]:
    capsum[m + "_ci"] = cap.groupby("capacity")[m].apply(lambda x: half_ci(x.values))
capsum.to_csv(os.path.join(OUT, "capacity_summary.csv"), float_format="%.3f")

# 4. Перевірка: batch за capacity = 1 збігається з fifo (спільні rng-seed)
f = rules[(rules.rule == "fifo") & (rules.n == 3) & (rules.rate == 0.2)].sort_values("seed")
c1 = cap[cap.capacity == 1].sort_values("seed")
same = bool(np.allclose(f.wait_all.values, c1.wait_all.values)
            and np.allclose(f.deliv.values, c1.deliv.values)
            and np.allclose(f.dist.values, c1.dist.values))
print("batch (capacity = 1) збігається з fifo в усіх 10 повторах:", same)

# 5. Рисунок: W_всі залежно від кількості кур'єрів
colors = {"fifo": "#257de0", "nearest": "#f47230", "batch": "#00b894"}
fig, axes = plt.subplots(1, 3, figsize=(9, 3.2), sharey=True)
for ax, rate in zip(axes, [0.05, 0.10, 0.20]):
    for rule in ["fifo", "nearest", "batch"]:
        s = summary[(summary["lambda"] == rate) & (summary.rule == rule)].sort_values("c")
        ax.errorbar(range(len(s)), s.wait_all, yerr=s.wait_all_ci, marker="o", capsize=3,
                    color=colors[rule], label=rule)
        ax.set_xticks(range(len(s)))
        ax.set_xticklabels(s.c.astype(int))
    ax.set_title(f"λ = {rate:.2f}")
    ax.set_xlabel("Кількість кур'єрів c")
axes[0].set_ylabel("Середнє очікування W_всі, тіки")
axes[0].legend()
fig.tight_layout()
fig.savefig(os.path.join(OUT, "wait_all_by_couriers.png"), dpi=150)

# 6. Короткий звіт у консоль
print("\nКлючовий сценарій c = 3, lambda = 0,20 (W_всі, тіки):")
print(summary[(summary["lambda"] == 0.2) & (summary.c == 3)][["rule", "wait_d", "qage", "wait_all", "wait_all_ci"]].round(1).to_string(index=False))
print("\nМісткість batch (W_всі):")
print(capsum["wait_all"].round(1).to_string())
print("\nГотово. Таблиці й рисунок записано в", OUT)
sys.exit(0 if same else 1)
