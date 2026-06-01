from datetime import date as date_type

# Armazenamento em memória (simula banco de dados)
_intakes = []
_next_id = 1
_goal_ml = 2000  # meta padrão: 2000ml


def get_goal():
    return _goal_ml


def set_goal(ml: int):
    global _goal_ml
    _goal_ml = ml


def add_intake(amount_ml: int, date_str: str = None, note: str = None):
    global _next_id
    record = {
        "id": _next_id,
        "amount_ml": amount_ml,
        "date": date_str if date_str else str(date_type.today()),
        "note": note,
    }
    _intakes.append(record)
    _next_id += 1
    return record


def get_intakes_by_date(date_str: str):
    return [i for i in _intakes if i["date"] == date_str]


def get_all_intakes():
    return list(reversed(_intakes))


def summary_for_date(date_str: str):
    intakes = get_intakes_by_date(date_str)
    total = sum(i["amount_ml"] for i in intakes)
    goal = get_goal()
    return {
        "date": date_str,
        "total_ml": total,
        "goal_ml": goal,
        "remaining_ml": max(0, goal - total),
        "percentage": round((total / goal) * 100, 1) if goal > 0 else 0,
        "goal_reached": total >= goal,
        "intakes": intakes,
    }