import networkx as ntx
import os
import pandas as pd
import json

def getNetwork():
    scriptDir = os.path.dirname(os.path.abspath(__file__))
    try:
        return _loadNetwork(scriptDir)
    except:
        return _createNetwork(scriptDir)

def _createNetwork(scriptDir: str = ""):
    nodes = {}
    nodeInd = 0
    graph = ntx.DiGraph()

    nodeInd = _processSpeciesSpeciesInteractions(graph, nodes, scriptDir, nodeInd)
    nodeInd = _processSpeciesLocationInteractions(graph, nodes, scriptDir, nodeInd)
    
    graph.graph["nodeDict"] = json.dumps(nodes)

    file_path = os.path.join(scriptDir, "data/processed/network.graphml")
    ntx.write_graphml(graph, file_path)
    return graph

def _processSpeciesSpeciesInteractions(graph: ntx.DiGraph, nodeDict: dict, scriptDir: str = "", nodeInd: int = 0):
    file_path = os.path.join(scriptDir, "data/raw/SpeciesInteractions_EID2.csv")
    df = pd.read_csv(file_path)
    for cargo_name, cargo_class, carrier_name, carrier_class, count, _, _, _ in df.values:
        cargo_ind = nodeDict.get(cargo_name)
        carrier_ind = nodeDict.get(carrier_name)
        if cargo_ind == None:
            nodeDict[cargo_name] = nodeInd
            graph.add_node(str(nodeInd), name = cargo_name, classification = cargo_class, type="species")
            cargo_ind = nodeInd
            nodeInd += 1
        if carrier_ind == None:
            nodeDict[carrier_name] = nodeInd
            graph.add_node(str(nodeInd), name = carrier_name, classification = carrier_class, type="species")
            carrier_ind = nodeInd
            nodeInd += 1
        graph.add_edge(str(cargo_ind), str(carrier_ind), confiability = count, type="affect")
    
    return nodeInd

def _processSpeciesLocationInteractions(graph: ntx.DiGraph, nodeDict: dict, scriptDir: str = "", nodeInd: int = 0):
    file_path = os.path.join(scriptDir, "data/raw/LocationInteractions_EID2.csv")
    df = pd.read_csv(file_path)
    for species_name, species_class, country, _, count, _, _, _ in df.values:
        species_ind = nodeDict.get(species_name)
        country_ind = nodeDict.get(country)
        if species_ind == None:
            nodeDict[species_name] = nodeInd
            graph.add_node(str(nodeInd), name = species_name, classification = species_class, type="species")
            species_ind = nodeInd
            nodeInd += 1
        if country_ind == None:
            nodeDict[country] = nodeInd
            graph.add_node(str(nodeInd), name = country, type="country")
            country_ind = nodeInd
            nodeInd += 1
        graph.add_edge(str(species_ind), str(country_ind), confiability = count, type="found")
    
    return nodeInd

def _loadNetwork(scriptDir: str = ""):
    file_path = os.path.join(scriptDir, "data/processed/network.graphml")
    return ntx.read_graphml(file_path)