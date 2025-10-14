from numpy import *#Usado para trabalhar com matrizes
from random import randint
from graph import Graph
from prisioner import Prisioner
from minotaur import Minotaur
def combate(prisioner, minotaur):
    if prisioner.get_position() == minotaur.get_position() and minotaur.is_alive:
            odds = randint(1, 100)
            if odds > 1: 
                prisioner.die()
                print("O prisioneiro morreu")   
            else:
                minotaur.die()
                print("O minotauro morreu")
if __name__ == '__main__':
    matrix = []

    # Abertura e leitura do arquivo de amostra
    with open("labirinto_conexo.txt", "r") as f:
        for line in f:
            line = line.strip()

            if not line:
                continue

            if (line[0] == "n"):
                n = int(line[3:]) # Vertices
            elif (line[0] == "m"):
                m = int(line[3:]) # Arestas
            elif (line[0] == "e"):
                enter = int(line[3:]) # Entrada do prisioneiro
            elif (line[0] == "s"):
                escape = int(line[3:]) # Saída do prisioneiro
            elif (line[0] == "M"):
                start = int(line[3:]) # Inicio do minotauro
            elif (line[0] == "p"):
                pg = int(line[3:]) # Percepção do minotauro
            elif (line[0] == "a"):
                t = int(line[3:]) # Tempo de comida
            else:
                row = line.split()
                matrix.append(row)

    # Verificação básica de dados obtidos
    if (len(matrix) != n):
        print("Matriz de pesos inválida.")
        exit(1)
    elif(enter == escape):
        print("Entrada igual à saída.")
        exit(1)

    is_pursuing = False

    # Definição de informações inicias do ciclo de simulação
    maze = Graph(matrix, n)
    maze_distances = maze.distances()
    prisioner_path = maze.get_path(enter, escape) # O prisioneiro executa uma rota pré programada, faz sentido e mais fácil do que fazer em tempo real
    minotaur_path = maze.dfs(start) # O minotauro também, mas ele pode mudar de rota depois
    prisioner = Prisioner(t, enter)
    minotaur = Minotaur(start, pg)

    prisioner_path = maze.dfs_novelo_de_la(enter)
    minotaur_path = maze.dfs_novelo_de_la(start)

    i = 1
    j = 1

    # Início do ciclo de simulação
    while prisioner.get_position() != escape and prisioner.is_alive:
        # Cálculo das posições atuais
        pos_prisioner = prisioner.get_position()
        pos_minotaur = minotaur.get_position()

        distance = maze_distances[pos_prisioner, pos_minotaur]
        # Verificação de detecção
        if minotaur.detect(distance):
            is_pursuing = True
        else:
            is_pursuing = False
        
        # Verificação da morte por fome
        if prisioner.starved():
            print("O prisioneiro morreu de fome!")
            prisioner.die()
            break

        # Verificação de fim de rota
        if i >= len(prisioner_path):
            print("Prisioneiro ficou sem rota!")
            prisioner.die()
            break
        if j >= len(minotaur_path):
            print("Minotauro terminou sua patrulha.")
            minotaur_path = maze.dfs_novelo_de_la(minotaur.get_position)
            j = 1
            if j < len(minotaur_path):
                step2 = minotaur_path[j]
            else:
                step2 = minotaur.get_position() 
        else:
            # Definição do próximo passo do minotauro
            step2 = minotaur_path[j]
            j += 1

        # Recálculo de rota caso esteja perseguindo
        if is_pursuing:
            pursuit_path = maze.get_path(minotaur.get_position(), prisioner.get_position())
            minotaur_path = pursuit_path
            j = 1

        # Definição do próximo passo do prisioneiro
        step1 = prisioner_path[i]
        i += 1

        # Execução de movimento
        loss = maze.get_weight(pos_prisioner, step1)
        prisioner.andar(step1, loss)
        minotaur.andar(step2)

        # Verificação de escape do prisioneiro
        if prisioner.get_position() == escape:
            continue
        
        combate(prisioner, minotaur)

        if is_pursuing and j < len(minotaur_path):
            step2 =minotaur_path[j]
            minotaur.andar(step2)
            j+=1
            combate(prisioner, minotaur)
                
    # Relatório de status do prisioneiro após fim da simulação
    if prisioner.get_position() == escape and prisioner.is_alive:
        print("O prisioneiro escapou!")
    elif not prisioner.is_alive:
        print("O prisioneiro morreu")
    else:
        print("O prisioneiro se perdeu no labirinto...")

    # Relatório de caminhos após fim da simulação
    print(f"Caminho do prisioneiro: {prisioner.path}")
    print(f"Caminho do minotauro: {minotaur.path}")
