API = 1
ADDON_ID = "example.battery"
TAB = "Батарея"


def charge(model, battery):
    """Заряд в процентах"""
    level = int(battery.split("level:")[1].split()[0])
    scale = int(battery.split("scale:")[1].split()[0])
    if scale <= 0:
        return "Неизвестная шкала заряда"
    percent = round(100 * level / scale)
    state = "Низкий заряд" if percent < 20 else "Заряд"
    return f"{model} · {state} {percent}%"


def temperature(battery):
    """Температура батареи"""
    if "temperature:" not in battery:
        return "Датчик температуры недоступен"
    degrees = int(battery.split("temperature:")[1].split()[0]) / 10
    return f"Температура батареи {degrees} °C"
