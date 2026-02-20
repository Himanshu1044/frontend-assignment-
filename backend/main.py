from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict

app = FastAPI()

# Enable CORS for frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # React default port
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class Node(BaseModel):
    id: str

class Edge(BaseModel):
    source: str
    target: str

class Pipeline(BaseModel):
    nodes: List[Node]
    edges: List[Edge]

def is_dag(num_nodes: int, edges: List[Edge]) -> bool:
    """
    Check if the graph is a Directed Acyclic Graph (DAG).
    Uses DFS to detect cycles.
    """
    # Build adjacency list
    graph = {i: [] for i in range(num_nodes)}
    node_id_to_index = {}
    
    # Map node IDs to indices
    index = 0
    for edge in edges:
        if edge.source not in node_id_to_index:
            node_id_to_index[edge.source] = index
            index += 1
        if edge.target not in node_id_to_index:
            node_id_to_index[edge.target] = index
            index += 1
    
    # Build adjacency list using indices
    for edge in edges:
        source_idx = node_id_to_index[edge.source]
        target_idx = node_id_to_index[edge.target]
        graph[source_idx].append(target_idx)
    
    # DFS to detect cycle
    WHITE, GRAY, BLACK = 0, 1, 2
    color = [WHITE] * num_nodes
    
    def has_cycle(node):
        if color[node] == GRAY:
            return True  # Back edge found, cycle detected
        if color[node] == BLACK:
            return False  # Already processed
        
        color[node] = GRAY
        for neighbor in graph[node]:
            if has_cycle(neighbor):
                return True
        color[node] = BLACK
        return False
    
    # Check all nodes
    for node in range(num_nodes):
        if color[node] == WHITE:
            if has_cycle(node):
                return False
    
    return True

@app.get('/')
def read_root():
    return {'Ping': 'Pong'}

@app.post('/pipelines/parse')
def parse_pipeline(pipeline: Pipeline):
    """
    Parse the pipeline and return:
    - num_nodes: Number of nodes
    - num_edges: Number of edges
    - is_dag: Whether the graph is a DAG
    """
    num_nodes = len(pipeline.nodes)
    num_edges = len(pipeline.edges)
    dag_status = is_dag(num_nodes, pipeline.edges)
    
    return {
        'num_nodes': num_nodes,
        'num_edges': num_edges,
        'is_dag': dag_status
    }