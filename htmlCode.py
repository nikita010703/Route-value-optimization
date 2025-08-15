
def mainFrame():
    return "<!DOCTYPE html> \
    <html lang=\"ru\">\
    <head>\
    <meta charset=\"UTF-8\">\
    <meta name=\"viewport\" content=\"width=device-width, initial-scale=1.0\">\
    <title>Расчет</title>\
    <style>\
        html, body {\
        margin: 0;\
        padding: 0;\
        height: 100%;\
        }\
        body {\
        display: flex;\
        flex-direction: column;\
        justify-content: center;\
        align-items: center;\
        background-color: #fff;\
        font-family: Arial, sans-serif;\
        }\
        img {\
        max-width: 30%;\
        height: auto;\
        margin-top: 20px;\
        }\
    </style>\
    </head>\
    <body>\
    <h1>Ожидание результатов расчёта</h1>\
    </body>\
    </html>"

def notFound():
    return "<!DOCTYPE html> \
    <html lang=\"ru\">\
    <head>\
    <meta charset=\"UTF-8\">\
    <meta name=\"viewport\" content=\"width=device-width, initial-scale=1.0\">\
    <title>Расчет</title>\
    <style>\
        html, body {\
        margin: 0;\
        padding: 0;\
        height: 100%;\
        }\
        body {\
        display: flex;\
        flex-direction: column;\
        justify-content: center;\
        align-items: center;\
        background-color: #fff;\
        font-family: Arial, sans-serif;\
        }\
        img {\
        max-width: 30%;\
        height: auto;\
        margin-top: 20px;\
        }\
    </style>\
    </head>\
    <body>\
    <h1>Не найдено ни одного маршрута</h1>\
    </body>\
    </html>"