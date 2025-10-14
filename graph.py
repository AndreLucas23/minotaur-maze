from math import inf
from numpy import *

class Graph:
    def __init__(self, matrix, n, directed=False):
        self.directed = directed
        # 1. Representação por Lista de Adjacência (primária)
        self.adj_list = {i: {} for i in range(1, n+1)}
        for i in range(n):
            for j in range(n):
                peso = matrix[i][j]
                if peso != 'N':  # Existe aresta
                    self.adj_list[i+1][j+1] = int(peso)
                
        def parse_val(x):
            return int(x) if x != "N" else inf

        # 2. Representação por Matriz de Peso (sincronizada)
        self.weight_matrix = array([
            [parse_val(c) if c != 'N' else inf for c in row] for row in matrix
            ])

        # Atributos auxiliares para a matriz
        self._node_count = n
        self._node_to_idx = {i+1: i for i in range(n)}
        self._idx_to_node = {i: i+1 for i in range(n)}
        self._predecessors = array([
            [i if matrix[i][j] != "N" else None for j in range(n)]
            for i in range(n)
        ])

    def __repr__(self):
        """Retorna uma representação da lista de adjacência."""
        graph_str = ''
        if not self.adj_list:
            return "Graph is empty\n"
        for node, neighbors in self.adj_list.items():
            # Formata os vizinhos para exibir o peso
            neighbors_str = ', '.join([f"{neighbor}({weight})" for neighbor, weight in neighbors.items()])
            graph_str += f'{node} -> {neighbors_str}\n'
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
        self.adj_list[node] = {}
        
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

    def dfs_novelo_de_la(self, start):
        """
        Método público para iniciar a busca em profundidade no estilo "novelo de lã".
        """
        if start not in self.adj_list:
            return [] # Retorna vazio se o nó de início não existe no grafo

        visited = set()
        order = []
        self._dfs_recursive_helper(start, visited, order)
        return order

    def _dfs_recursive_helper(self, node, visited, order):
        """
        Método auxiliar recursivo que executa a busca.
        Agora é um método da classe e utiliza self.adj_list.
        """
        visited.add(node)
        order.append(node)

        # Acessa os vizinhos do nó usando a lista de adjacência da classe
        # Usamos .get() para evitar erros se um nó não tiver arestas de saída
        neighbors = self.adj_list.get(node, {}).keys()

        for neighbor in neighbors:
            if neighbor not in visited:
                self._dfs_recursive_helper(neighbor, visited, order)
                # Ao retornar da recursão, adicionamos o nó pai (backtracking)
                order.append(node)

    def get_weight(self, from_node, to_node):
        """
        Retorna o peso da aresta entre from_node e to_node.
        
        Se a aresta existir, retorna seu peso (um número inteiro).
        Se a aresta não existir, retorna inf (infinito).
        """
        try:
            # Acessa o dicionário de vizinhos de from_node e, em seguida,
            # o peso da aresta para to_node.
            return self.adj_list[from_node][to_node]
        except KeyError:
            # Ocorre um KeyError se from_node não estiver no grafo
            # ou se to_node não for um vizinho de from_node.
            # Em ambos os casos, a aresta não existe.
            return inf

    def distances(self):
        # Executa Floyd Wharshall
        # Esse método deve ser chamado apenas uma vez assim que todo o labirinto for preenchido
        d = self.weight_matrix.copy()
        n = self._node_count
        
        for k in range(n):
            for i in range(n):
                for j in range(n):
                    if d[i][j] > d[i][k] + d[k][j]:
                        d[i][j] = d[i][k] + d[k][j]
                        self._predecessors[i][j] = self._predecessors[k][j]
        
        return d # Retorna as distâncias para o main e salva os predecessores dentro do objeto
    
    def get_path(self, from_node, to_node):
        #Só pode ser executado após a função distances ser chamada
        from_idx = self._node_to_idx[from_node]
        to_idx = self._node_to_idx[to_node]

        if self._predecessors[from_idx][to_idx] is None:
            return []

        path = [to_node]
        current_idx = to_idx

        while current_idx != from_idx:
            predecessor_idx = self._predecessors[from_idx][current_idx]

            if predecessor_idx is None or predecessor_idx == current_idx:
                return []

            current_node = self._idx_to_node[predecessor_idx]
            path.insert(0, current_node)
            current_idx = predecessor_idx

        return path
    