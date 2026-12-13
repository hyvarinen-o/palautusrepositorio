from kps_yksinpeli import KPSYksinpeli
from tekoaly_parannettu import TekoalyParannettu


class KPSParempiTekoaly(KPSYksinpeli):
    def __init__(self):
        super().__init__(TekoalyParannettu(10))
