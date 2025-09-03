class Process:

    def __init__(self, id, priority, burst_time, name):
        # Inicializa o processo com um ID, tempo de burst (tempo de execução necessário)
        self.id = id
        self.burst_time = burst_time
        self.start_time = None  # Tempo de início do processo, inicialmente None
        self.end_time = None  # Tempo de término do processo, inicialmente None
        self.created_time = None
        self.remaining_time = burst_time  # Tempo restante para a conclusão do processo
        self.name = name
        self.priority = priority

    def __repr__(self):
        # Representação legível de um processo, útil para depuração
        return f"Process {self.id}, priority = {self.priority} burst_time={self.burst_time}, remaining_time={self.remaining_time}"
