import requests
import random
import time

url = "http://127.0.0.1:5000/api/data"

while True:
    velocidade = random.uniform(0, 200)
    rpm = random.uniform(0, 8000)
    temperatura = random.uniform(0, 120)
    data = {
        "velocidade": velocidade,
        "rpm": rpm,
        "temperatura": temperatura
    }
    response = requests.post(url, json=data)
    print(response.status_code)
    time.sleep(1)