
from collections import deque  # Importa deque da coleção, que é usada como fila

# Classe Process representa um processo


class RoundRobinScheduler:

    def __init__(self) -> None:
        self.queue = deque([])

    def add_process(self, process):
        self.queue.append(process)

    def choose_process(self):
        if len(self.queue) == 0:
            return None
        return self.queue.popleft()

    def ran_process(self, process, finished: bool, previous_time):
        if not finished:
            self.queue.append(process)


# Exemplo de uso
#processos = [Process(1, 10), Process(2, 20), Process(3, 12)]  # Cria três processos com diferentes tempos de execução
#algorithm = RoundRobinScheduler(processos)
#algorithm.run_schedule(5)  # Executa o escalonador com um quantum de 5 unidades de tempo
