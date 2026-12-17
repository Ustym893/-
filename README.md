# Моделювання логістичних завдань в мультиагентному середовищі NetLogo

Курсова робота: імітаційна модель доставки замовлень кур'єрами зі складу в NetLogo та порівняння
трьох правил вибору замовлення — **fifo** (найстаріше), **nearest** (найближче) і **batch**
(найстаріше плюс найближчі сусіди, до `capacity` замовлень за рейс).

Автор: Перепелиця Устим-Олег, група ФЕІ-35, ЛНУ імені Івана Франка.

## Склад репозиторію

| Папка | Вміст |
|---|---|
| `delivery-model/` | модель `delivery.nlogox` (NetLogo 7.0.4) |
| `delivery-model/results/` | таблиці BehaviorSpace (416 запусків) та проміжні підсумки й графіки |
| `analysis/` | скрипт `analyze.py`, `requirements.txt`, `README.md`, `output/` з таблицями й рисунком |

## Модель

Поле 33 × 33 патчі, склад у точці (0, 0). Кур'єри мають стани `idle`, `delivering`, `returning`;
замовлення з'являються з імовірністю λ (`order-rate`) за тік.

Параметри інтерфейсу: `num-couriers` (1–20), `order-rate` (0–1), `rule` (fifo / nearest / batch),
`capacity` (1–10, для batch), `rng-seed`, `max-ticks`.

Показники: `avg-wait` (Wд — очікування доставлених замовлень), `avg-queue-age` (Aч — вік замовлень,
що ще в черзі), `avg-wait-all` (Wвсі — очікування за всіма замовленнями).

### Запуск

1. Встановіть [NetLogo 7.0.4](https://ccl.northwestern.edu/netlogo/).
2. Відкрийте `delivery-model/delivery.nlogox`.
3. Натисніть **setup**, потім **go**.

### Експерименти BehaviorSpace

Tools → BehaviorSpace. Наявні експерименти: `quick-check` (пілотний, 6 запусків), `rules-comparison`
(fifo, nearest; 240), `batch-comparison` (batch, capacity = 3; 120), `batch-capacity`
(capacity 1, 2, 3, 5, 8; 50). Результати зберігайте у форматі Table в `delivery-model/results/`.

## Аналіз результатів

```bash
cd analysis
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 analyze.py
```

Скрипт читає CSV з `delivery-model/results/` і записує в `analysis/output/` середні за сценаріями з
95 % довірчими інтервалами, парні різниці правил на спільних `rng-seed`, вплив місткості та рисунок.
Детальніше — в [`analysis/README.md`](analysis/README.md).

## Основні результати

Для c = 3 кур'єри, λ = 0,20 (середнє очікування за всіма замовленнями Wвсі, тіки): fifo — 214,
nearest — 163, batch — 48. За слабкого навантаження (ρ ≤ 0,53) відмінності між правилами
недостовірні. Перевага batch значною мірою зумовлена місткістю рейсу, а не самим способом вибору.
Модель не валідовано на реальних даних.
