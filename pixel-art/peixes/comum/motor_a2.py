"""Motor da direção A2, a aprovada: o motor.py com contorno seletivo sem alternância, pixels soltos
e cantos em L corrigidos pela mesma regra do `conferir`, e cores quase iguais unidas."""
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from motor import *
from motor import Tela as TelaBase

PERTO = 24                          # distância em RGB abaixo da qual o conferir chama duas cores de quase iguais
rgb = lambda c: [int(c[i:i + 2], 16) for i in (1, 3, 5)]


class Tela(TelaBase):
    def __init__(self, w, h): super().__init__(w, h); self.brilho = set()

    def contorno(self, m, cor=K, luz=None, onde=None):
        self.linhas |= {cor} | ({luz} if luz else set()); b = borda(m)
        a = {(x, y) for x, y in b if luz and ((x, y + 1) in m or ((x + 1, y) in m and (x, y - 1) not in m))}
        for _ in range(3):                                   # trechos inteiros acesos ou apagados
            n = {}
            for x, y in b:
                v = [(x + i, y + j) for i in (-2, -1, 0, 1, 2) for j in (-2, -1, 0, 1, 2) if (x + i, y + j) in b]
                n[x, y] = sum(q in a for q in v) * 2 > len(v)
            a = {q for q in b if n[q]} if luz else set()
        for x, y in b:
            if onde and not onde(x, y): continue
            self.por(x, y, luz if (x, y) in a else cor); self.traco.add((x, y))

    def ponto(self, x, y, c):
        """Pixel de propósito (brilho do olho): a limpeza não mexe."""
        self.por(x, y, c); self.brilho.add((x, y))

    def une(self):
        while True:
            u = {}
            for c in self.p.values(): u[c] = u.get(c, 0) + 1
            par = [(sum((i - j) ** 2 for i, j in zip(rgb(a), rgb(b))) ** .5, a, b) for a in u for b in u if a < b]
            d, a, b = min(par)
            if d >= PERTO: return self
            if a == K or (b != K and u[a] >= u[b]): a, b = b, a      # a vira b
            self.p = {q: b if c == a else c for q, c in self.p.items()}
            if a in self.linhas: self.linhas = (self.linhas - {a}) | {b}

    def limpa(self):
        super().limpa()
        for _ in range(6):
            mexeu = False; E = self.linhas; linha = lambda x, y: self.p.get((x, y)) in E
            for x, y in sorted(self.p):
                if (x, y) in self.brilho or not linha(x, y): continue
                o = [(a, b) for a, b in V4 if linha(x + a, y + b)]
                if len(o) != 2 or o[0][0] * o[1][0] + o[0][1] * o[1][1]: continue
                h, v = o[0][0] or o[1][0], o[0][1] or o[1][1]
                if linha(x + h, y + v) or (linha(x + 2 * h, y) and linha(x, y + 2 * v)): continue
                f1, f2 = self.p.get((x - h, y)), self.p.get((x, y - v))
                if (f1 is None) != (f2 is None): continue            # tirar abriria um furo no contorno
                if f1 is None: del self.p[x, y]
                else: self.p[x, y] = f1
                mexeu = True
            for (x, y), c in sorted(self.p.items()):
                if (x, y) in self.brilho: continue
                viz = [self.p.get((x + a, y + b)) for a, b in V8]
                if c in viz: continue
                fora = None in [self.p.get((x + a, y + b)) for a, b in V4]
                op = [v for v in viz if v and (v in E) == (fora or c in E)] or [v for v in viz if v]
                if op: self.p[x, y] = max(sorted(set(op)), key=op.count); mexeu = True
            if not mexeu: break
        return self
