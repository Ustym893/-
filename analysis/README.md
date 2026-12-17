# Аналіз результатів експериментів

Скрипт `analyze.py` обробляє CSV-файли, які записав BehaviorSpace
(папка `../delivery-model/results/`), і відтворює числа з розділу 3 пояснювальної записки.

## Склад

| Файл | Призначення |
|---|---|
| `analyze.py` | обробка результатів |
| `requirements.txt` | потрібні бібліотеки Python |
| `output/` | таблиці та рисунок, які створює скрипт |

Вхідні дані (`../delivery-model/results/`): `rules-comparison.csv` (fifo, nearest; 240 запусків),
`batch-comparison.csv` (batch, capacity = 3; 120), `batch-capacity.csv` (capacity 1, 2, 3, 5, 8; 50),
`quick-check.csv` (пілотний запуск; 6). Усього 416 запусків.

## Запуск (macOS / Linux)

```bash
cd analysis
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 analyze.py
```

## Що обчислює скрипт

1. Середні за сценаріями з півширинами 95 % довірчих інтервалів (t-розподіл Стьюдента, 10 повторів, t = 2,262) — `output/summary_by_scenario.csv`.
2. Парні різниці правил за однаковими `rng-seed` (nearest − fifo, batch − fifo, batch − nearest) для W_всі, W_д, A_ч та найдовшого очікування; ознака `signif` = ДІ не містить нуля — `output/paired_differences.csv`.
3. Вплив місткості кур'єра в правилі batch (c = 3, λ = 0,20) — `output/capacity_summary.csv`.
4. Перевірку: batch за capacity = 1 збігається з fifo в усіх 10 повторах (код завершення 0, якщо збіг є).
5. Рисунок `output/wait_all_by_couriers.png` — середнє очікування за всіма замовленнями залежно від кількості кур'єрів.

Оціночне навантаження ρ = λ·S/c, де S = 2d + 1 ≈ 26,25 тіка, d ≈ 12,63 патча — середня відстань між двома випадковими точками поля 33 × 33.

## Відтворення самих запусків

Відкрийте `../delivery-model/delivery.nlogox` у NetLogo 7.0.4, виберіть Tools → BehaviorSpace і запустіть
експерименти `rules-comparison`, `batch-comparison`, `batch-capacity`; результати зберігайте у форматі Table у `../delivery-model/results/`.
