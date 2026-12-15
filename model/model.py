import networkx as nx

from database.dao import DAO


class Model:
    def __init__(self):
        """Definire le strutture dati utili"""
        self._peso_ottimo = None
        self._percorso_ottimo = []
        self._dao = DAO()
        self.G = nx.Graph()
        self._id_map = {}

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
            elif tipo_strada=="sterrata":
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
        if not lista_archi:
            return None,None
        lista_pesi=[]
        for arco in lista_archi:
            lista_pesi.append(arco[2]["weight"]) #Creo lista con valori solo dei pesi
        peso_minimo=min(lista_pesi)
        peso_massimo=max(lista_pesi)
        return peso_minimo, peso_massimo

    def count_edges_by_threshold(self, soglia):
        """
        Conta il numero di archi con peso < soglia e > soglia
        :param soglia: soglia da considerare nel conteggio degli archi
        :return minori: archi con peso < soglia
        :return maggiori: archi con peso > soglia
        """
        minori=0
        maggiori=0
        for u,v,weight in self.G.edges(data=True):
            peso=weight["weight"]
            if peso>soglia:
                maggiori+=1
            elif peso<soglia:
                minori+=1
        return minori, maggiori

    """Implementare la parte di ricerca del cammino minimo"""
    def trova_cammino_minimo(self,soglia):
        #Condizioni
        # che ricerchi il cammino più breve (somma dei pesi minima)
        #Il percorso deve essere composto solo da archi con peso maggiore di una soglia S.
        #Il percorso deve contenere almeno 2 archi (quindi almeno 3 nodi, per evitare soluzioni banali di un solo arco).
        self._percorso_ottimo=[]
        self._peso_ottimo=float("inf")
        for nodo in self.G.nodes():
            self._ricorsione(soglia,
                             parziale=[nodo], #Lo considero il nodo di partenza
                             peso_attuale=0,
                             )

        return self._percorso_ottimo,self._peso_ottimo


    def _ricorsione(self,soglia,parziale,peso_attuale):
        if peso_attuale<self._peso_ottimo and len(parziale)>=3:
            self._peso_ottimo=peso_attuale
            self._percorso_ottimo=parziale.copy()
        ultimo_visitato=parziale[-1]

        for vicino in self.G.neighbors(ultimo_visitato):
            peso=self.G[vicino][ultimo_visitato]["weight"]
            if peso>soglia and vicino not in parziale:
                parziale.append(vicino)
                self._ricorsione(soglia,parziale,peso_attuale+peso)
                parziale.pop()


    def trova_cammino_minimo_nx(self, soglia):
        # Creo un nuovo grafo con solo gli archi con peso > soglia (self.G non viene toccato)
        grafo_filtrato = nx.Graph()
        for u, v, dati in self.G.edges(data=True):
            peso = dati["weight"]
            if peso > soglia:
                grafo_filtrato.add_edge(u, v, weight=peso)

        percorso_ottimo = []
        peso_ottimo = float("inf")

        # Provo ogni nodo come nodo centrale del cammino (vicino1 - nodo - vicino2)
        for nodo in grafo_filtrato.nodes():
            peso1 = float("inf")
            vicino1 = None
            peso2 = float("inf")
            vicino2 = None

            # Cerco i due archi più leggeri che partono da questo nodo
            for vicino in grafo_filtrato.neighbors(nodo):
                peso = grafo_filtrato[nodo][vicino]["weight"]
                if peso < peso1:
                    peso2 = peso1
                    vicino2 = vicino1
                    peso1 = peso
                    vicino1 = vicino
                elif peso < peso2:
                    peso2 = peso
                    vicino2 = vicino

            # Se il nodo ha almeno 2 vicini, ho trovato due archi validi
            if vicino2 is not None:
                peso_totale = peso1 + peso2
                if peso_totale < peso_ottimo:
                    peso_ottimo = peso_totale
                    percorso_ottimo = [vicino1, nodo, vicino2]

        return percorso_ottimo, peso_ottimo

