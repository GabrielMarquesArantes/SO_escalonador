import os
from threading import Thread
import time
from cfs import CFSScheduler
from process import Process
from round_robin import RoundRobinScheduler
from prioridade import PriorityScheduler
from cfs import CFSScheduler
from tkinter import Tk, Entry, Button, Label, StringVar
from schedule import Schedule

schedule = None
process_var = None


def add_process():
  global schedule
  user_input = input_var.get()
  process = process_from_string(user_input)
  if process is None:
    feedback_var.set('Input inválido!')
    return
  schedule.add_process(process)
  feedback_var.set(f"Processo {process.id} adicionado")

  time.sleep(2)
  feedback_var.set("")


def time_passed_callback():
  time_var.set(f"Tempo: {schedule.current_time}")


def executing_process_callback(process):
  global process_var

  if process_var != None:
    process_var.set(
        f"Processo {process.id} está executando - Falta {process.remaining_time}s "
    )


def finished_process_callback():

  finished_processes = schedule.finished_processes()
  if process_var != None and len(finished_processes) == len(
      schedule.processes):
    process_var.set(f"Processos terminados atualmente")

  results = ""
  for process in finished_processes:
    results += f"Processo {process.id} criado em {process.created_time}, começou em {process.start_time}s e terminou em {process.end_time}s\n"
  output_var.set(results)


# read
def start_schedule():

  global schedule
  with open("entradaEscalonador.txt", "r") as file:
    linhas = file.readlines()
  processos = []

  scheduler_option, time_quantum = linhas[0].split("|")

  for linha in linhas[1:]:

    processo = process_from_string(linha)
    if processo == None:
      print(f"Erro ao ler a linha: {linha}")
      continue
    processos.append(processo)

  schedule = Schedule(choose_scheduler(scheduler_option), scheduler_option,
                     [], int(time_quantum), executing_process_callback,
                      finished_process_callback, time_passed_callback)

  for process in processos:
    schedule.add_process(process)


def process_from_string(linha):
  try:
    nome, id_processo, tempo, prioridade = linha.strip().split("|")
    if nome == None or id_processo == None or tempo == None or prioridade == None:
      return None
    prioridade_int = int(prioridade)
    if prioridade_int >= 100:
      prioridade_int = 99  # Máximo aceitado de prioridade é 100
    processo = Process(int(id_processo), prioridade_int, int(tempo), nome)
    return processo
  except:
    return None


def start_gui():
  root = Tk()
  root.title(f"Scheduler Input - {schedule.scheduler_name}")

  global input_var, output_var, process_var, feedback_var, time_var
  input_var = StringVar()
  output_var = StringVar()
  process_var = StringVar()
  feedback_var = StringVar()
  time_var = StringVar()

  Label(root, textvariable=time_var).grid(row=0, column=0)
  Label(root, textvariable=process_var).grid(row=1, column=0)
  Label(root, text="Insira nome|id|tempo|prioridade:").grid(row=2, column=0)
  Entry(root, textvariable=input_var).grid(row=3, column=1)
  Button(root, text="Enviar", command=add_process).grid(row=4,
                                                        column=0,
                                                        columnspan=2)

  Label(root, textvariable=feedback_var).grid(row=5, column=0, columnspan=2)
  Label(root, textvariable=output_var).grid(row=6, column=0, columnspan=2)

  root.mainloop()


def choose_scheduler(scheduler_option):

  if scheduler_option == "alternanciaCircular":
    return RoundRobinScheduler()

  elif scheduler_option == "prioridade":
    return PriorityScheduler()
   #IMPLEMENTADO EM C
  elif scheduler_option == "loteria":
    return LoteryScheduler()
  elif scheduler_option == "CFS":
    return CFSScheduler()


start_schedule()
# Executa a função de espera em uma thread separada
schedule_thread = Thread(target=schedule.run_schedule)
schedule_thread.start()

start_gui()