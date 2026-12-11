from database.DB_connect import DBConnect
from model.magazzino import Magazzino
from model.rotta import Rotta


class DAO:
    """
    Implementare tutte le funzioni necessarie a interrogare il database.
    """
    @staticmethod
    def get_magazzini():
        cnx = DBConnect.get_connection()
        result = []
        if cnx is None:
            print("❌ Errore di connessione al database.")
            return None

        cursor = cnx.cursor(dictionary=True)
        query = """ SELECT * FROM magazzino  """
        try:
            cursor.execute(query)
            for row in cursor:
                magazzino=Magazzino(
                    id=row["id"],
                    nome=row["nome"],
                    citta=row["citta"],
                    superficie=row["superficie"],
                    capienza=row["capienza"],
                    attivo=row["attivo"],
                )
                result.append(magazzino)
        except Exception as e:
            print(f"Errore durante la query get_magazzini: {e}")
            result = None
        finally:
            cursor.close()
            cnx.close()

        return result



    @staticmethod
    def get_rotte_valide(anno):
        cnx = DBConnect.get_connection()
        result = []
        if cnx is None:
            print("❌ Errore di connessione al database.")
            return None

        cursor = cnx.cursor(dictionary=True)
        query = """ select *
                    from rotta r 
                    where anno<=%s   """
        try:
            cursor.execute(query,(anno,))
            for row in cursor:
                rotta=Rotta(
                    id=row["id"],
                    id_magazzino1=row["id_magazzino1"],
                    id_magazzino2=row["id_magazzino2"],
                    distanza=float(row["distanza"]),
                    tipo_strada=row["tipo_strada"],
                    durata=row["durata"],
                    anno=row["anno"],
                )
                result.append(rotta)
        except Exception as e:
            print(f"Errore durante la query get_rotte_valide: {e}")
            result = None
        finally:
            cursor.close()
            cnx.close()

        return result



