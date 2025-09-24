from numpy import *#Usado para trabalhar com matrizes
from math import inf
from random import randint

class Graph:

    def __init__(self, matrix, n, directed=False):

        self.directed = directed
        # 1. Representação por Lista de Adjacência (primária)
        self.adj_list = {i: {} for i in range(1, n+1)}
        for i in range(n):
            for j in range(n):
                peso = matrix[i][j]
                if peso != inf:  # existe aresta
                    self.adj_list[i+1][j+1] = peso

        def parse_val(x):
            return float(x) if x != "N" else inf

        # 2. Representação por Matriz de Peso (sincronizada)
        self.weight_matrix = array([[parse_val(c) for c in row] for row in matrix], dtype=float)

        
        self.weight_matrix = empty((0, 0))
        
        # Atributos auxiliares para a matriz
        self._node_count = 0
        self._node_to_idx = {}
        self._idx_to_node = {}
        self._predecessors = empty((0,0))

    def __repr__(self):
        """Retorna uma representação da lista de adjacência."""
        graph_str = ''
        if not self.adj_list:
            return "Graph is empty\n"
        for node, neighbors in self.adj_list.items():
            # Formata os vizinhos para exibir o peso
            neighbors_str = ', '.join([f"{neighbor}({weight})" for neighbor, weight in neighbors.items()])
            graph_str += f'{node} -> {{{neighbors_str}}}\n'
        return graph_str
    
    def show_matrix(self):#Não quis apagar
        """Exibe a matriz de peso de forma legível."""
        if self._node_count == 0:
            print("Weight matrix is empty")
            return
        
        header = "      " + " ".join([f"{self._idx_to_node[i]:^5}" for i in range(self._node_count)])
        s = header + "\n" + "-" * len(header) + "\n"
        for i in range(self._node_count):
            row_header = f"{self._idx_to_node[i]:<5} |"
            row_values = " ".join([f"{self.weight_matrix[i, j]:^5.1f}" for j in range(self._node_count)])
            s += f"{row_header} {row_values}\n"
        print(s)

    def add_node(self, node):

        if node in self.adj_list:
            raise ValueError(f"Node '{node}' already exists.")
        
        # --- Atualiza a Lista de Adjacência ---
        self.adj_list[node] = set()
        
        # --- Atualiza a Matriz de Peso 2---
        self._node_to_idx[node] = self._node_count
        self._idx_to_node[self._node_count] = node
        
        old_size = self._node_count
        self._node_count += 1
        
        #ajusta a matriz com a entrada do novo nó
        new_matrix = full((self._node_count, self._node_count), inf)
        if old_size > 0:
            new_matrix[:old_size, :old_size] = self.weight_matrix
        fill_diagonal(new_matrix, 0)
        
        self.weight_matrix = new_matrix

    def remove_node(self, node):

        if node not in self.adj_list:
            raise ValueError(f"Node '{node}' does not exist.")

        # --- Atualiza a Matriz de Peso (primeiro, pois precisamos do índice) ---
        idx_to_remove = self._node_to_idx[node]
        self.weight_matrix = delete(delete(self.weight_matrix, idx_to_remove, axis=0), idx_to_remove, axis=1)
        
        self._node_count -= 1
        del self._node_to_idx[node]
        del self._idx_to_node[idx_to_remove]
        
        # Reconstroi os mapeamentos para manter a consistência
        # (Isso é necessário após a exclusão de uma linha/coluna da matriz)
        new_node_to_idx, new_idx_to_node = {}, {}
        for i, old_idx in enumerate(sorted(self._idx_to_node.keys())):
            n = self._idx_to_node[old_idx]
            new_node_to_idx[n] = i
            new_idx_to_node[i] = n
        self._node_to_idx, self._idx_to_node = new_node_to_idx, new_idx_to_node

        # --- Atualiza a Lista de Adjacência ---
        del self.adj_list[node]
        for neighbors in self.adj_list.values():
            neighbors.pop(node, None) # Remove 'node' se for vizinho de alguém

    def add_edge(self, from_node, to_node, weight=1.0):
        
        if from_node not in self.adj_list:
            self.add_node(from_node)
        if to_node not in self.adj_list:
            self.add_node(to_node)
        
        # --- Atualiza a Lista de Adjacência ---
        self.adj_list[from_node][to_node] = weight
        if not self.directed:
            self.adj_list[to_node][from_node] = weight
            
        # --- Atualiza a Matriz de Peso ---
        idx_from = self._node_to_idx[from_node]
        idx_to = self._node_to_idx[to_node]
        self.weight_matrix[idx_from, idx_to] = weight
        if not self.directed:
            self.weight_matrix[idx_to, idx_from] = weight

    def remove_edge(self, from_node, to_node):
        """Remove uma aresta de ambas as representações."""
        if from_node not in self.adj_list or to_node not in self.adj_list[from_node]:
            raise ValueError("Edge does not exist.")

        # --- Atualiza a Lista de Adjacência ---
        del self.adj_list[from_node][to_node]
        if not self.directed:
            del self.adj_list[to_node][from_node]

        # --- Atualiza a Matriz de Peso ---
        idx_from = self._node_to_idx[from_node]
        idx_to = self._node_to_idx[to_node]
        self.weight_matrix[idx_from, idx_to] = inf
        if not self.directed:
            self.weight_matrix[idx_to, idx_from] = inf

    def get_neighbors(self, node):
        return self.adj_list.get(node, set())
    
    def has_node(self, node):
        return node in self.adj_list
    
    def has_edge(self, from_node, to_node):
        if from_node in self.adj_list:
            return to_node in self.adj_list[from_node]
        return False
    
    def get_nodes(self):
        return list(self.adj_list.keys())

    def get_edges(self):
        edges = []
        for from_node, neighbors in self.adj_list.items():
            for to_node in neighbors:
                edges.append((from_node, to_node))
        return edges

    def bfs(self, start):
        visited = set()
        queue = [start]
        order = []
        while queue:
            node = queue.pop(0)
            if node not in visited:
                visited.add(node)
                order.append(node)
                neighbors = self.get_neighbors(node)
                for neighbor in neighbors:
                    if isinstance(neighbor, tuple):
                        neighbor = neighbor[0]
                    if neighbor not in visited:
                        queue.append(neighbor)
        return order

    def dfs(self, start):
        visited = set()
        stack = [start]
        order = []
        while stack:
            node = stack.pop()
            if node not in visited:
                visited.add(node)
                order.append(node)
                neighbors = self.get_neighbors(node)
                for neighbor in sorted(neighbors, reverse=True):
                    if isinstance(neighbor, tuple):
                        neighbor = neighbor[0]
                    if neighbor not in visited:
                        stack.append(neighbor)
        return order

    def distances(self):
        #Executa Floyd Wharshall
        #Esse método deve ser chamado apenas uma vez assim que todo o labirinto for preenchido
        d = self.weight_matrix.copy()
        n = self._node_count
        self._predecessors = full((n, n), None, dtype= object)
        indices = arange(n)
        fill_diagonal(self._predecessors, indices)
        
        for k in range(n):
            for i in range(n):
                for j in range(n):
                    d[i, j] = min(d[i, j], d[i, k] + d[k, j])
                    if d[i, j] > d[i, k] + d[k, j]:
                        d[i, j] = d[i, k] + d[k, j]
                        self._predecessors[i, j] = self._predecessors[k, j]
        
        return d #Retorna as distâncias para o main e salva os predecessores dentro do objeto
    
    def get_path(self, from_node, to_node):
        #Só pode ser executado após a função distances ser chamada
        from_idx = self._node_to_idx[from_node]
        to_idx = self._node_to_idx[to_node]
        father = self._predecessors[from_idx]
        u = to_idx
        aux = father[u]
        path = []
        while u != aux and aux != None:
            path.append(u)
            u = aux
            aux = father[u]
        return path

class Prisioner:
    def __init__(self, comida, initial_position):
        self.comida = comida
        self.position = initial_position
        self.path = [initial_position]
        self.is_alive = True
    
    def andar(self, new_position):
        self.comida -= 1
        self.position = new_position
        self.path.append(new_position)

    def die(self):
        self.is_alive = False

    def get_position(self):
        return self.position

class Minotaur:
    #Minotaur extends prisioner?
    def __init__(self, initial_position, perception):
        self.position = initial_position
        self.path = [initial_position]
        self.is_alive = True
        self.perception = perception
        self._detected = False

    def get_position(self):
        return self.position
    
    def andar(self, new_position):
        self.position = new_position
        self.path.append(new_position)

    def detect(self, distance):
        return distance <= self.perception and not self._detected
    
    def die(self):
        self.is_alive = False

matrix = []
with open("graph_info.txt", "r") as f:
    for line in f:
        line = line.strip()

        if not line:
            continue

        if (line[0] == "n"):
            n = int(line[3:]) #vertices
        elif (line[0] == "m"):
            m = int(line[3:]) #arestas
        elif (line[0] == "e"):
            enter = int(line[3:]) #entrada prisioneiro
        elif (line[0] == "s"):
            exit = int(line[3:]) #saida prisioneiro
        elif (line[0] == "M"):
            start = int(line[3:]) #inicio minotauro
        elif (line[0] == "p"):
            pg = int(line[3:]) #percepção minotauro
        elif (line[0] == "a"):
            t = int(line[3:]) #tempo de comida
        else:
            row = line.split()
            matrix.append(row)
if (len(matrix) != n):
    print("Matriz de pesos inválida.")
    exit(1)
elif(enter == exit):
    print("Entrada igual à saída.")
    exit(1)
        

# t = int(input())
# n = int(input())
# exit = int(input())
# enter = int(input())
# start = int(input())
# pg = int(input())

maze = Graph(matrix, n)
prisioner_path = maze.dfs(enter)#O prisioneiro executa uma rota pré programada, faz sentido e mais fácil do que fazer em tempo real
minotaur_path = maze.dfs(start)# O minotauro também, mas ele pode mudar de rota depois
maze_distances = maze.distances()
prisioner = Prisioner(t, enter)
minotaur = Minotaur(start, pg)

i = 1
j = 1# Índices para seguir as listas
while prisioner.get_position() != exit and prisioner.is_alive:

    step1 = prisioner_path[i]
    step2 = minotaur_path[j]
    distance = maze_distances[step1, step2]
    prisioner.andar(step1)
    minotaur.andar(step2)

    if minotaur.detect(distance):
        '''
        O caminho de perseguição ainda deve ser ajustado, se ambos dão um passo a cada iteração, então tem a possibilidade
        de, mesmo detectando, o minotauro não alcance o prisioneiro.
        '''
        pursuit_path = maze.get_path(step2, step1)
        minotaur_path = pursuit_path
        j = -1#Caso o caminho seja resetado na próxima iteração já começa em 0
    if prisioner.get_position() == minotaur.get_position():
        odds = randint(1, 10)
        if odds <= 5:#50%
            prisioner.die()
        else:
            minotaur.die()
    i+=1
    j+=1