#!/usr/bin/env python3
import pandas as pd
import networkx as nx
from pyvis.network import Network

csv_file = "./output/graph.csv"
df = pd.read_csv(csv_file)
print("CSV columns:", df.columns.tolist())

G = nx.Graph()
for _, row in df.iterrows():
    user1 = str(row['user1_name'])
    user2 = str(row['user2_name'])
    G.add_edge(user1, user2, weight=int(row['weight']))

net = Network(height='800px', width='100%', notebook=False)

for node in G.nodes():
    net.add_node(node, label=node, title=node, size=15, color='skyblue')

for u, v, data in G.edges(data=True):
    net.add_edge(u, v, value=data['weight'], title=f"Weight: {data['weight']}")

net.barnes_hut(gravity=-8000, central_gravity=0.3, spring_length=250, spring_strength=0.001, damping=0.09)

output_file = "./output/graph.html"
net.write_html(output_file)
print("Graph saved to:", output_file)
