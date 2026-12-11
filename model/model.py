import networkx as nx

from database.dao import DAO


class Model:
    def __init__(self):
        """Definire le strutture dati utili"""
        self._lista_pesi = []
        self._dao = DAO()
        self.G = nx.Graph()
        self._id_map = {}
        self._minori=0
        self._maggiori=0

    def build_weighted_graph(self, year: int):
        """
        Costruisce il grafo pesato dei magazzini considerando solo le rotte con campo `anno` <= year passato
        come argomento.
        Il peso del grafo è dato dal prodotto "distanza * fattore_strada"
        """


        #Creo dizionario che ha come chiave id del magazzino e come valore l'oggetto magazzino
        magazzini=self._dao.get_magazzini()
        for magazzino in magazzini:
            id_magazzino = magazzino.id
            self._id_map[id_magazzino]=magazzino

        #Resetto grafo
        self.G.clear()

        #Creo il grafo
        rotte_valide=self._dao.get_rotte_valide(year)
        for rotta in rotte_valide:
            tipo_strada = rotta.tipo_strada
            distanza = rotta.distanza
            #Capisco in che strada mi trovo per calcolare peso grafo
            if tipo_strada=="autostrada":
                peso=distanza
            elif tipo_strada=="statale":
                peso=distanza*1.5
            else:
                peso=distanza*2
            #A questo punto ho calcolato peso archi,posso aggiungerli al grafo
            magazzino1=self._id_map.get(rotta.id_magazzino1)
            magazzino2 = self._id_map.get(rotta.id_magazzino2)
            self.G.add_edge(magazzino1,magazzino2, weight=peso)


    def get_edges_weight_min_max(self):
        """
        Restituisce min e max peso degli archi nel grafo
        :return: il peso minimo degli archi nel grafo
        :return: il peso massimo degli archi nel grafo
        """
        #Lista con informazioni ([(0, 1, {}), (1, 2, {}), (2, 3, {'weight': 5})]) di questo tipo
        lista_archi=self.G.edges.data()
        for arco in lista_archi:
            self._lista_pesi.append(arco[2]["weight"]) #Creo lista con valori solo dei pesi
        peso_minimo=min(self._lista_pesi)
        peso_massimo=max(self._lista_pesi)
        return peso_minimo, peso_massimo

    def count_edges_by_threshold(self, soglia):
        """
        Conta il numero di archi con peso < soglia e > soglia
        :param soglia: soglia da considerare nel conteggio degli archi
        :return minori: archi con peso < soglia
        :return maggiori: archi con peso > soglia
        """

        for peso in self._lista_pesi:
            if peso < soglia:
                self._minori+=1
            elif peso>soglia:
                self._maggiori+=1
        return self._minori, self._maggiori

    """Implementare la parte di ricerca del cammino minimo"""
    # TODO
