# utils/heuristics.py
import math

class Heuristics:
    @staticmethod
    def none(p1, p2):
        """Dijkstra: 无启发式"""
        return 0

    @staticmethod
    def manhattan(p1, p2):
        """Manhattan: 适用于4方向 (上下左右)"""
        return abs(p1[0] - p2[0]) + abs(p1[1] - p2[1])

    @staticmethod
    def chebyshev(p1, p2):
        """Chebyshev: 适用于8方向，且对角线代价=1 (King's Move)"""
        return max(abs(p1[0] - p2[0]), abs(p1[1] - p2[1]))

    @staticmethod
    def euclidean(p1, p2):
        """Euclidean: 真实距离，适用于任意角度或8方向(对角线代价>1)"""
        return math.sqrt((p1[0] - p2[0])**2 + (p1[1] - p2[1])**2)