import networkx as ntx
from Loader import *

def analyzeNewPathogens(graph: ntx.DiGraph, species: str, source: str, destination: str):
    pathogens = []
    inEdges = list(graph.in_edges(species))
    for pathogen, _ in inEdges:
        if (graph.has_edge(pathogen, source) and 
                not graph.has_edge(pathogen, destination) and
                pathogen not in pathogens):

            pathogens.append(pathogen)
    return pathogens

def analyzeNewHosts(graph: ntx.DiGraph, destination: str, pathogens: list[str]):
    newHosts = []
    for pathogen in pathogens:
        outEdges = [host for _, host, data in list(graph.out_edges(pathogen, data=True)) if data["type"] == "affect"]
        for host in outEdges:
            if graph.has_edge(host, destination) and host not in newHosts:
                newHosts.append(host)
    return newHosts

def analyzePotentialHosts(graph: ntx.DiGraph, destination: str, pathogens: list[str]):
    alfas = []
    for pathogen in pathogens:
        hosts = [host for _, host, data in list(graph.out_edges(pathogen, data=True)) if data["type"] == "affect"]
        n = len(hosts)
        div = (n - 1) * n / 2
        alfa = 0
        for i in range(n):
            for e in range(i+1, n):
                alfa += compareNeighborhoods(graph, hosts[i], hosts[e])
        if alfa == 0:
            alfas.append(9999999)
        else:
            alfas.append(alfa/div)

    species = [specie for specie, _ in list(graph.in_edges(destination))]
    potentialHosts = [[] for _ in pathogens]
    i = 0
    for pathogen in pathogens:
        hosts = [host for _, host, data in list(graph.out_edges(pathogen, data=True)) if data["type"] == "affect"]
        for specie in species:
            alfa = 0
            for host in hosts:
                if (graph.nodes.get(host)["classification"] == graph.nodes.get(specie)["classification"]):
                    alfa += 3 * compareNeighborhoods(graph, specie, host)
                else:
                    alfa += compareNeighborhoods(graph, specie, host)

            alfa = alfa / len(hosts)
            if (alfa >= 0.85 * alfas[i] and 
            specie not in potentialHosts[i]):
                potentialHosts[i].append(specie)
        i += 1
    
    return potentialHosts

def compareNeighborhoods(graph: ntx.DiGraph, host1: str, host2: str):
    pathogensHost1 = set([pathogen for pathogen, _ in graph.in_edges(host1)])
    pathogensHost2 = [pathogen for pathogen, _ in graph.in_edges(host2)]
    count = 0
    for pathogen in pathogensHost2:
        if pathogen in pathogensHost1:
            count += 1
    return count

def analize(graph: ntx.DiGraph, source: str, specie: str, destination: str):
    pathogens = analyzeNewPathogens(graph, specie, source, destination)
    newHosts = analyzeNewHosts(graph, destination, pathogens)
    mightBeNewHosts = analyzePotentialHosts(graph, destination, pathogens)
    return pathogens, newHosts, mightBeNewHosts
