import matplotlib.pyplot as plt
from time import time
import random
import heapq


def fifo(vetor_dados: list, tam_registrador: int) -> int:
    vetor: list = []
    q_hit = 0
    for i_processo in vetor_dados:
        if i_processo in vetor:
            q_hit += 1
            continue

        if len(vetor) < tam_registrador:
            vetor.append(i_processo)
        else:
            vetor.pop(0)
            vetor.append(i_processo)
    return q_hit


def fifo_2(vetor_dados: list, tam_registrador: int) -> int:
    vetor: list = []
    vetor_r: list = []
    q_hit = 0

    for i_processo in vetor_dados:
        if i_processo in vetor:
            q_hit += 1
            index = vetor.index(i_processo)
            vetor_r[index] = True
            continue

        if len(vetor) < tam_registrador:
            vetor.append(i_processo)
            vetor_r.append(False)
        else:
            index = 0
            while True:
                if index > len(vetor) - 1:
                    index = 0

                if vetor_r[index] is True:
                    vetor_r[index] = False
                    index += 1
                else:
                    vetor.pop(index)
                    vetor_r.pop(index)
                    vetor.append(i_processo)
                    vetor_r.append(False)
                    break

    return q_hit


def nfu(vetor_dados: list, tam_registrador: int) -> int:
    vetor: list = []
    vetor_controle: list = []
    q_hit = 0

    for i_processo in vetor_dados:
        if i_processo in vetor:
            q_hit += 1
            target_index = vetor.index(i_processo)
            vetor_controle[target_index] = vetor_controle[target_index] + 1
        else:
            if len(vetor) < tam_registrador:
                vetor.append(i_processo)
                vetor_controle.append(1)
            else:
                minimo = min(vetor_controle)
                index = vetor_controle.index(minimo)
                vetor[index] = i_processo
                vetor_controle[index] = 1
    return q_hit


def lru(vetor_dados: list, tam_registrador: int) -> int:
    vetor: list = []
    vetor_controle: list = []
    q_hit = 0
    contador = 0

    for i_processo in vetor_dados:
        if i_processo in vetor:
            q_hit += 1
            target_index = vetor.index(i_processo)
            vetor_controle[target_index] = contador
        else:
            if len(vetor) < tam_registrador:
                vetor.append(i_processo)
                vetor_controle.append(contador)
            else:
                minimo = min(vetor_controle)
                index = vetor_controle.index(minimo)
                vetor[index] = i_processo
                vetor_controle[index] = contador

        contador += 1

    return q_hit


def otimo(vetor_dados: list, tam_registrador: int) -> int:
    if tam_registrador <= 0:
        return 0

    n = len(vetor_dados)
    proximo_uso = [0] * n
    ultima_posicao = {}
    infinito = float("inf")

    for i in range(n - 1, -1, -1):
        pagina = vetor_dados[i]
        proximo_uso[i] = ultima_posicao.get(pagina, infinito)
        ultima_posicao[pagina] = i

    memoria = set()
    proximos_na_memoria = {}
    heap = []
    q_hit = 0

    for i, pagina in enumerate(vetor_dados):
        prox = proximo_uso[i]

        if pagina in memoria:
            q_hit += 1
            proximos_na_memoria[pagina] = prox
            heapq.heappush(heap, (-prox, pagina))
            continue

        if len(memoria) < tam_registrador:
            memoria.add(pagina)
            proximos_na_memoria[pagina] = prox
            heapq.heappush(heap, (-prox, pagina))
            continue

        while True:
            neg_prox, vitima = heapq.heappop(heap)
            if vitima in memoria and proximos_na_memoria[vitima] == -neg_prox:
                memoria.remove(vitima)
                del proximos_na_memoria[vitima]
                break

        memoria.add(pagina)
        proximos_na_memoria[pagina] = prox
        heapq.heappush(heap, (-prox, pagina))

    return q_hit


def gera_referencias_localidade(
        quantidade_total: int,
        num_paginas: int,
        working_set: int = 30,
        fase_len: int = 500,
        p_local: float = 0.90,
        alpha_zipf: float = 1.3,
) -> list:
    paginas = list(range(1, num_paginas + 1))
    pesos_zipf = [1.0 / (i ** alpha_zipf) for i in range(1, num_paginas + 1)]

    def cria_working_set() -> list:
        s = set()
        while len(s) < min(working_set, num_paginas):
            s.add(random.choices(paginas, weights=pesos_zipf, k=1)[0])
        return list(s)

    refs = []
    ws = cria_working_set()

    for t in range(quantidade_total):
        if t % fase_len == 0:
            ws = cria_working_set()

        if random.random() < p_local:
            refs.append(random.choice(ws))
        else:
            refs.append(random.choices(paginas, weights=pesos_zipf, k=1)[0])

    return refs


if __name__ == '__main__':

    tempo_inicial: float = time()

    random.seed(42)

    quantidade_total: int = 1000000
    num_paginas: int = 500

    vetor = gera_referencias_localidade(
        quantidade_total=quantidade_total,
        num_paginas=num_paginas,
        working_set=30,
        fase_len=500,
        p_local=0.90,
        alpha_zipf=1.3,
    )

    tamanhos: list = list(range(1, 51))

    hits_fifo: list = []
    hits_fifo2: list = []
    hits_nfu: list = []
    hits_lru: list = []
    hits_otimo: list = []

    for tam_vetor in tamanhos:
        hits_fifo.append(fifo(vetor, tam_vetor))
        hits_fifo2.append(fifo_2(vetor, tam_vetor))
        hits_nfu.append(nfu(vetor, tam_vetor))
        hits_lru.append(lru(vetor, tam_vetor))
        hits_otimo.append(otimo(vetor, tam_vetor))

    print(f"Total de acessos: {quantidade_total}")
    print(f"Num. de páginas possíveis: {num_paginas}")
    print(f"Tamanho final testado: {tamanhos[-1]}")
    print("Taxa de hit (no último tamanho):")
    print(f"  FIFO   : {hits_fifo[-1] / quantidade_total:.3f}")
    print(f"  FIFO 2 : {hits_fifo2[-1] / quantidade_total:.3f}")
    print(f"  NFU    : {hits_nfu[-1] / quantidade_total:.3f}")
    print(f"  LRU    : {hits_lru[-1] / quantidade_total:.3f}")
    print(f"  OTIMO  : {hits_otimo[-1] / quantidade_total:.3f}")

    print(f"Tempo de processamento: {round(time() - tempo_inicial, 2)}s. ")

    hit_rate_fifo = [h / quantidade_total for h in hits_fifo]
    hit_rate_fifo2 = [h / quantidade_total for h in hits_fifo2]
    hit_rate_nfu = [h / quantidade_total for h in hits_nfu]
    hit_rate_lru = [h / quantidade_total for h in hits_lru]
    hit_rate_otimo = [h / quantidade_total for h in hits_otimo]

    fig, ax = plt.subplots()
    ax.plot(tamanhos, hit_rate_fifo, marker="o", label="FIFO")
    ax.plot(tamanhos, hit_rate_fifo2, marker="o", label="FIFO 2")
    ax.plot(tamanhos, hit_rate_nfu, marker="o", label="NFU")
    ax.plot(tamanhos, hit_rate_lru, marker="o", label="LRU")
    ax.plot(tamanhos, hit_rate_otimo, marker="o", label="OTIMO")

    ax.set_xlabel("Tamanho do registrador (frames)")
    ax.set_ylabel("Taxa de hit")
    ax.set_title("Taxa de hit vs tamanho")
    ax.grid(True, alpha=0.3)
    ax.legend()

    plt.show()
