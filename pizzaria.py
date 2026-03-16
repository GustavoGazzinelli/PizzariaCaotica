import threading
import queue
import random
import time
from math import sqrt
from timeit import default_timer
import matplotlib.pyplot as plt

PIZZAS_OBJETIVO = 30
fila_pedidos = queue.Queue()
forno = threading.Semaphore(3)
condicao = threading.Condition()
pizzas_produzidas = 0
pizzas_entregues = 0
lock_contagem = threading.Lock()

def eh_primo(x):
    if x < 2: return False
    if x == 2: return True
    if x % 2 == 0: return False
    for i in range(3, int(sqrt(x)) + 1, 2):
        if x % i == 0: return False
    return True

class Chefe(threading.Thread):
    def __init__(self, id):
        super().__init__()
        self.id = id

    def run(self):
        global pizzas_produzidas
        while True:
            with lock_contagem:
                if pizzas_produzidas >= PIZZAS_OBJETIVO:
                    break
                pizzas_produzidas += 1
            
            achou = False
            while not achou:
                n = random.randint(10**13, 10**14)
                if eh_primo(n):
                    achou = True
            
            with forno:
                print(f"[Chefe {self.id}] Assando pizza {n}...")
                time.sleep(random.uniform(0.05, 0.1))
                
                with condicao:
                    fila_pedidos.put(n)
                    condicao.notify_all()

class Entregador(threading.Thread):
    def __init__(self, id):
        super().__init__()
        self.id = id

    def run(self):
        global pizzas_entregues
        while True:
            with condicao:
                while fila_pedidos.empty() and pizzas_entregues < PIZZAS_OBJETIVO:
                    condicao.wait()
                
                if pizzas_entregues >= PIZZAS_OBJETIVO and fila_pedidos.empty():
                    break
                
                if not fila_pedidos.empty():
                    pizza = fila_pedidos.get()
                    pizzas_entregues += 1
                    print(f"[Entregador {self.id}] Entregou: {pizza} ({pizzas_entregues}/{PIZZAS_OBJETIVO})")
                    condicao.notify_all()

def simular(n_chefs, n_entregadores):
    global pizzas_produzidas, pizzas_entregues
    pizzas_produzidas = 0
    pizzas_entregues = 0
    
    threads_chefs = [Chefe(i+1) for i in range(n_chefs)]
    threads_entregas = [Entregador(i+1) for i in range(n_entregadores)]
    
    inicio = default_timer()
    
    for t in threads_chefs + threads_entregas:
        t.start()
        
    for t in threads_chefs + threads_entregas:
        t.join()
        
    return default_timer() - inicio

if __name__ == "__main__":
    configs = [
        (1, 1),
        (2, 2),
        (4, 4),
        (8, 8),
        (12, 12),
        (16, 16)
    ]

    tempos = []
    labels = []

    for c, e in configs:
        tempo = simular(c, e)
        print(f"\nRESULTADO: {c} Chefs e {e} Entregadores concluíram em {tempo:.2f}s\n" + "-"*40)

        tempo = simular(c, e)
        
        tempos.append(tempo)
        labels.append(f"{c}C+{e}E")
        
        print(f"Tempo: {tempo:.2f}s")
        print("-" * 30)

    tempo_base = tempos[0]
    speedups = [tempo_base / t for t in tempos]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))

    ax1.plot(labels, tempos, marker='o', color='red', linestyle='-', linewidth=2)
    ax1.set_title('Tempo Total de Execução')
    ax1.set_xlabel('Configuração (Chef + Entregador)')
    ax1.set_ylabel('Segundos')
    ax1.grid(True, ls='--')

    ax2.plot(labels, speedups, marker='s', color='blue', linestyle='-', linewidth=2)
    ax2.set_title('Speedup S(N)')
    ax2.set_xlabel('Configuração')
    ax2.set_ylabel('Fator de Aceleração')
    ax2.grid(True, ls='--')

    plt.tight_layout()
    plt.show()