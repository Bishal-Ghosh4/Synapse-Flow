from fastapi import FastAPI, Form
from fastapi.middleware.cors import CORSMiddleware
import json

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In a real app, restrict this to frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get('/')
def read_root():
    return {'Ping': 'Pong'}

@app.post('/pipelines/parse')
async def parse_pipeline(pipeline: str = Form(...)): # Changed to POST to match frontend behavior
    try:
        data = json.loads(pipeline)
        nodes = data.get('nodes', [])
        edges = data.get('edges', [])
        
        num_nodes = len(nodes)
        num_edges = len(edges)
        
        # Calculate if it's a DAG (Directed Acyclic Graph)
        # Create adjacency list
        adj_list = {node['id']: [] for node in nodes}
        for edge in edges:
            source = edge.get('source')
            target = edge.get('target')
            if source in adj_list and target in adj_list:
                adj_list[source].append(target)
                
        # Cycle detection using DFS
        visited = set()
        rec_stack = set()
        
        def is_cyclic(node_id):
            visited.add(node_id)
            rec_stack.add(node_id)
            
            for neighbor in adj_list.get(node_id, []):
                if neighbor not in visited:
                    if is_cyclic(neighbor):
                        return True
                elif neighbor in rec_stack:
                    return True
                    
            rec_stack.remove(node_id)
            return False
            
        is_dag = True
        for node in nodes:
            node_id = node['id']
            if node_id not in visited:
                if is_cyclic(node_id):
                    is_dag = False
                    break
                    
        return {'num_nodes': num_nodes, 'num_edges': num_edges, 'is_dag': is_dag}
        
    except json.JSONDecodeError:
        return {'status': 'error', 'message': 'Invalid JSON format in pipeline field'}
    except Exception as e:
        return {'status': 'error', 'message': str(e)}
