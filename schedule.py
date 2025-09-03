import time


# Função para simulação de tempo usado do processo
def time_process(time_slice):
  time.sleep(2)
  #time.sleep(time_slice / 1000)  # Pausa para simular o tempo de execução em milissegundos


class Schedule:

  def __init__(self, scheduler, schedular_name, processes, time_quantum,
               executing_process_callback, finished_process_callback,
               time_passed_callback):
    self.processes = processes
    self.scheduler_name = schedular_name
    self.time_quantum = time_quantum
    self.scheduler = scheduler
    self.current_process = None
    self.current_time = 0
    self.time_passed_callback = time_passed_callback
    self.executing_process_callback = executing_process_callback
    self.finished_process_callback = finished_process_callback

  def add_process(self, process):
    process.created_time = self.current_time
    self.processes.append(process)
    self.scheduler.add_process(process)

  def finished_processes(self):
    finished_processes = []
    for process in self.processes:
      if process.remaining_time == 0:
        finished_processes.append(process)
    return finished_processes

  def run_schedule(self):
    # Cria uma fila (deque) a partir da lista de processos

    # Loop principal que executa enquanto houver processos na fila
    while True:  #self.queue:
      # Remove o primeiro processo da fila
      process = self.scheduler.choose_process()

      if process == None:
        time.sleep(1)
        continue

      # Se o processo ainda não foi iniciado, define seu tempo de início
      if process.start_time is None:
        print(f"Começar processo {process.id}")
        process.start_time = self.current_time
      else:
        print(f"Continuar processo {process.id}")

      self.current_process = process

      self.executing_process_callback(process)

      #print(f"It has {process.remaining_time} remaining time")
      # Simula a execução do processo por um tempo igual ao mínimo entre o quantum e o tempo restante
      time_slice = min(self.time_quantum, process.remaining_time)
      time_process(time_slice
                   )  # Pausa para simular o tempo de execução em milissegundos
      self.current_time += time_slice  # Atualiza o tempo passado
      self.time_passed_callback()
      process.remaining_time -= time_slice  # Subtrai o tempo executado do tempo restante do processo

      finished = process.remaining_time == 0
      # Verifica se o processo foi concluído
      if finished:
        process.end_time = self.current_time  # Define o tempo de término do processo
        # Primeiro print: informa que o processo foi concluído e o tempo exato em que isso ocorreu
        print(
            f"Processo {process.id} concluído em {process.end_time} unidades de tempo."
        )

        self.finished_process_callback()

      self.scheduler.ran_process(process, finished,
                                 process.remaining_time + time_slice)
