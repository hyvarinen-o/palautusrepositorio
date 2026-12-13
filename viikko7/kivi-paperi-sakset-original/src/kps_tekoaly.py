from kps_yksinpeli import KPSYksinpeli
from tekoaly import Tekoaly


class KPSTekoaly(KPSYksinpeli):
    def __init__(self):
        super().__init__(Tekoaly())
