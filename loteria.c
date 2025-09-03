#include <pthread.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <unistd.h>

#define MAX_LINE_LENGTH 100

int running = 1; // Verifica se o programa está rodando
pthread_mutex_t mutex = PTHREAD_MUTEX_INITIALIZER;
pthread_cond_t cond = PTHREAD_COND_INITIALIZER;

int numProcessos = 0; // Contador de processos
int tempoPorProcesso = 0; // Tempo de execução de cada processo (definido no arquivo de entrada)
int totalDeProcessos = 0; // Número de fatias de processos
int tempoEspera = 0; // Tempo de espera de cada processo

// Estrutura que define o processo
typedef struct Processo {
    char *nomeProcesso;
    int PID;
    int tempoDeExecucao;
    int bilhete;
    struct Processo *next;
} Processo;

Processo *head = NULL;

// Realiza o sorteio
int sorteio(Processo *head) {
    int totalBilhetes = 0;
    // Conta o total de bilhetes
    Processo *current = head;
    while (current) {
        totalBilhetes += current->bilhete;
        current = current->next;
    }
    // Cria um array com o total de bilhetes
    int *ticketArray = (int *)malloc(totalBilhetes * sizeof(int));
    if (!ticketArray) {
        printf("Erro na alocação de memória. Fim de programa.\n");
        exit(1);
    }

    // Preenche o array com os bilhetes
    int index = 0;
    current = head;
    while (current) {
        for (int j = 0; j < current->bilhete; j++) {
            ticketArray[index++] = current->PID;
        }
        current = current->next;
    }

    // Sorteia um número aleatório entre 0 e o total de bilhetes
    int winningIndex = rand() % totalBilhetes;
    int winner = ticketArray[winningIndex];

    free(ticketArray);
    return winner;
}

// Função lê o arquivo de entrada e adiciona os processos à lista
void *leArquivoECriaProcessos(void *arg) {
    FILE *fp = fopen("entradaEscalonador.txt", "r");
    if (!fp) {
        printf("Erro na abertura do arquivo. Fim de programa.\n");
        exit(1);
    }

    Processo *tail = NULL;
    char line[MAX_LINE_LENGTH];
    const char skip[2] = "|";

    while (fgets(line, sizeof(line), fp)) {
        line[strcspn(line, "\n")] = '\0';

        char *palavra = strtok(line, skip);
        if (!palavra || strcmp(palavra, "loteria") == 0) {
            palavra = strtok(NULL, skip);
            if (palavra) {
                tempoPorProcesso = atoi(palavra);
            }
            continue;
        }

        Processo *novoProcesso = (Processo *)malloc(sizeof(Processo));
        if (!novoProcesso) {
            printf("Erro na alocação de memória. Fim de programa.\n");
            fclose(fp);
            exit(1);
        }

        novoProcesso->nomeProcesso = strdup(palavra);
        novoProcesso->PID = atoi(strtok(NULL, skip));
        novoProcesso->tempoDeExecucao = atoi(strtok(NULL, skip));
        novoProcesso->bilhete = atoi(strtok(NULL, skip));
        novoProcesso->next = NULL;

        if (!head) {
            head = novoProcesso;
            tail = novoProcesso;
        } else {
            tail->next = novoProcesso;
            tail = novoProcesso;
        }

        numProcessos++;
    }

    fclose(fp);

    Processo *current = head;
    while (current) {
        printf("%s, PID: %d, Tempo de Execução restante: %d, Bilhete: %d\n",
               current->nomeProcesso,
               current->PID,
               current->tempoDeExecucao,
               current->bilhete);
        current = current->next;
    }
    printf("Tempo por processo: %d\n\n", tempoPorProcesso);
    return NULL;
}

// Processamento de cada processo
void *processa(void *arg) {
    Processo *current;
    int *tempoDeEspera = (int *)malloc(numProcessos * sizeof(int));

    int n =1;
    while (n) {
        pthread_mutex_lock(&mutex);
        if (head == NULL) {
            running = 0;
            pthread_cond_signal(&cond);
            pthread_mutex_unlock(&mutex);
            break;
        }
        int processoSorteado = sorteio(head);
        pthread_mutex_unlock(&mutex);

        printf("Processo sorteado foi o de ID: %d\n", processoSorteado);

        pthread_mutex_lock(&mutex);
        // Busca o processo sorteado na lista
        current = head;
        while (current != NULL) {
            if (current->PID == processoSorteado) {
                printf("%s está na CPU\n", current->nomeProcesso);
                sleep(1);
                tempoEspera += tempoPorProcesso;
                current->tempoDeExecucao -= tempoPorProcesso;
                totalDeProcessos++;

                if (current->tempoDeExecucao <= 0) {
                    current->bilhete = 0;
                    printf("%s encerrado.\n", current->nomeProcesso);
                    tempoDeEspera[current->PID] = tempoEspera;
                    printf("Tempo de espera: %d\n", tempoEspera);

                    // Remove o processo
                    if (head == current) {
                        head = current->next;
                    } else {
                        Processo *prev = head;
                        while (prev->next != current) {
                            prev = prev->next;
                        }
                        prev->next = current->next;
                    }

                    free(current->nomeProcesso);
                    free(current);
                }

                current = head; // Reinicia a lista para imprimir
                while (current) {
                    printf("%s, PID: %d, Tempo de Execução restante: %d, Bilhete: %d\n",
                           current->nomeProcesso,
                           current->PID,
                           current->tempoDeExecucao,
                           current->bilhete);
                    current = current->next;
                }
                printf("\n");
                break;
            }
            current = current->next;
        }
        pthread_mutex_unlock(&mutex);
    }

    for (int i = 0; i < numProcessos; i++) {
        printf("Processo %d levou %d para terminar\n", i, tempoDeEspera[i]);
    }

    free(tempoDeEspera);
    return NULL;
}

// Função que recebe inputs do usuário
void *receber_input_teclado(void *arg) {
    char input[100];
    int n = 1;
    while (n) {
        pthread_mutex_lock(&mutex);
        while (running) {
            pthread_mutex_unlock(&mutex);
            printf("Insira um novo processo no formato nomeProcesso|PID|tempoDeExecucao|bilhete: ");
            fgets(input, sizeof(input), stdin);
            input[strcspn(input, "\n")] = '\0';

            Processo *novoProcesso = (Processo *)malloc(sizeof(Processo));
            if (!novoProcesso) {
                printf("Erro na alocação de memória. Fim de programa.\n");
                exit(1);
            }

            char *token = strtok(input, "|");
            novoProcesso->nomeProcesso = strdup(token);
            novoProcesso->PID = atoi(strtok(NULL, "|"));
            novoProcesso->tempoDeExecucao = atoi(strtok(NULL, "|"));
            novoProcesso->bilhete = atoi(strtok(NULL, "|"));
            novoProcesso->next = NULL;

            pthread_mutex_lock(&mutex);
            Processo *tail = head;
            while (tail && tail->next != NULL) {
                tail = tail->next;
            }
            if (tail) {
                tail->next = novoProcesso;
            } else {
                head = novoProcesso;
            }
            numProcessos++; // Incrementa o número de processos
            pthread_mutex_unlock(&mutex);

            printf("%s adicionado, PID: %d, Tempo de Execucao: %d, Bilhete: %d\n",
                   novoProcesso->nomeProcesso,
                   novoProcesso->PID,
                   novoProcesso->tempoDeExecucao,
                   novoProcesso->bilhete);
        }

        pthread_cond_wait(&cond, &mutex);

        if (!running) {
            pthread_mutex_unlock(&mutex);
            n = 0;
            break;
        }

        pthread_mutex_unlock(&mutex);
    }
    return NULL;
}

int main() {
    pthread_t thread1, thread2;

    srand(time(NULL));
    leArquivoECriaProcessos(NULL);

    // Cria as threads
    if (pthread_create(&thread1, NULL, processa, (void *)head) != 0) {
        perror("Failed to create thread 1");
        return 1;
    }

    if (pthread_create(&thread2, NULL, receber_input_teclado, NULL) != 0) {
        perror("Failed to create thread 2");
        return 1;
    }

    pthread_join(thread1, NULL);
    pthread_join(thread2, NULL);

    printf("%d fatias de processo foram executadas.\n", totalDeProcessos);
    return 0;
}

