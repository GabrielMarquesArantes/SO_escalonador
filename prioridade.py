import heapq
from process import Process


# classe de função para escalonamento de processos
class PriorityScheduler:

    def __init__(self) -> None:
        self.heap = []  #inicializa a lista vazia

    # Função para adicionar elementos à heap máxima
    def add_process(self, processo):

        # Adiciona à heap uma tupla com o valor invertido e a estrutura de processos
        heapq.heappush(self.heap, (-processo.priority, processo))

    # retorna o maior elemento da heap
    def choose_process(self):
        return self.heap[0][1]

    # Rodei uma iteração do escalonador
    def ran_process(self, process, finished: bool, previous_time):
        if finished:  #caso o processo tenha terminado sua execução
            remover_maior(self.heap)


# Função para remover o maior elemento da heap máxima
def remover_maior(heap):
    # Remove o elemento com o maior valor (que estava invertido)
    return heapq.heappop(heap)[0]  # Retorna apenas a estrutura
