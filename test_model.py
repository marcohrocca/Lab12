from model.model import Model
year=2000
m=Model()
G=m.build_weighted_graph(year)
print(m.G.number_of_nodes(), m.G.number_of_edges())
print(m.get_edges_weight_min_max())
print(m.count_edges_by_threshold(40))