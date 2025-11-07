from Processor import *
from Loader import *
import random

MAX_ITERATIONS = 100

def findTest(graph: ntx.DiGraph, tabus: set[int] = set([])):
    node = random.randint(0, graph.number_of_nodes() - 1)
    for _ in range(graph.number_of_nodes() ** 2):
        if node in tabus:
            node = random.randint(0, graph.number_of_nodes() - 1)
            continue
        if graph.nodes.get(str(node))["type"] != "species":
            tabus.add(node)
            node = random.randint(0, graph.number_of_nodes() - 1)
            continue
        hosts = [host for _, host, data in list(graph.out_edges(str(node), data=True)) if data["type"] == "affect"]
        random.shuffle(hosts)
        n = len(hosts)
        for i in range(n):
            for e in range(i+1, n):
                host1 = hosts[i]
                host2 = hosts[e]
                locations1 = [location for _, location, data in list(graph.out_edges(host1, data=True)) if data["type"] == "found"]
                locations2 = [location for _, location, data in list(graph.out_edges(host2, data=True)) if data["type"] == "found"]
                for location1 in locations1:
                    for location2 in locations2:
                        if location1 != location2:
                            return str(node), host1, host2, location1, location2
        tabus.add(node)
        node = random.randint(0, graph.number_of_nodes() - 1)
    return None

def executeTest(graph: ntx.DiGraph, pathogen, host1, host2, location1, location2):
    graph.remove_edge(pathogen, host2)
    locationEdge = graph.edges.get((pathogen, location2))
    if locationEdge:
        graph.remove_edge(pathogen, location2)
    pathogens, newHosts, potentialHosts = analize(graph, location1, host1, location2)
    
    graph.add_edge(pathogen, host2, type = "affect")
    if locationEdge:
        graph.add_edge(pathogen, location2, type = "found")
    return pathogens, newHosts, potentialHosts

def analyzeResults(results: list):
    precision = 0
    discovered = 0
    miss = 0
    for host, pathogen, pathogens, newHosts, potentialHosts in results:
        if pathogen in pathogens:
            ind = pathogens.index(pathogen)
            if host in potentialHosts[ind]:
                precision += 1
        
        distinct = set()
        newHosts = set(newHosts)
        for potentialHost in potentialHosts:
            for h in potentialHost:
                if h not in distinct:
                    distinct.add(h)
        for h in distinct:
            if h not in newHosts:
                discovered += 1
        for h in newHosts:
            if h not in distinct:
                miss += 1
    return precision/MAX_ITERATIONS, discovered/MAX_ITERATIONS, miss/MAX_ITERATIONS

def main():
    graph = getNetwork()
    tabus = set([])
    results = []
    for _ in range(MAX_ITERATIONS):
        pathogen, host1, host2, location1, location2 = findTest(graph, tabus)
        pathogens, newHosts, potentialHosts = executeTest(graph, pathogen, host1, host2, location1, location2)
        results.append((host2, pathogen, pathogens, newHosts, potentialHosts))
    precision, newHosts, miss = analyzeResults(results)
    print(f"precision: {precision:.2f}, discovered: {newHosts:.2f}, misses: {miss:.2f}")

main()