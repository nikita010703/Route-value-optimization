from datetime import datetime, timedelta, time

def timeToStr(td:timedelta) -> str:
    # Получаем общее число секунд и преобразовываем его в целое (отбрасываем миллисекунды)
    total_seconds = int(td.total_seconds())
    hours = total_seconds // 3600
    minutes = (total_seconds % 3600) // 60
    seconds = total_seconds % 60
    return f"{hours}:{minutes:02d}:{seconds:02d}"

def time_to_timedelta(t: time) -> timedelta:
    return timedelta(
        hours=t.hour,
        minutes=t.minute,
        seconds=t.second,
        microseconds=t.microsecond
    )

def timeToFloat(time:datetime) -> float:
    return time.day * 24 + time.hour + time.minute / 60

def timeToFloat(time:timedelta) -> float:
    return time.days * 24 + time.seconds / 3600