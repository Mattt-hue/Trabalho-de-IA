#!/usr/bin/env python

"""GameAI.py: INF1771 GameAI File - Where Decisions are made."""
#############################################################
#Copyright 2020 Augusto Baffa
#
#Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:
#
#The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.
#
#THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
#
#############################################################
__author__      = "Augusto Baffa"
__copyright__   = "Copyright 2020, Rio de janeiro, Brazil"
__license__ = "GPL"
__version__ = "1.0.0"
__email__ = "abaffa@inf.puc-rio.br"
#############################################################

import random
from Map.Position import Position
from enum import Enum
from typing import List, Dict

LARGURA = 59
ALTURA = 34

# <summary>
# Game AI Example
# </summary>
class GameAI():

    player = Position()
    state = "ready"
    dir = "north"
    score = 0
    energy = 0

    obs = set()
    inimigo_a_frente = False
    levou_dano = False

    visitadas = set()
    perigosas = set()
    paredes = set()
    tentativas_pegar = {}
    tiros_sem_acerto = 0
    alerta = 0
    ignorar_dano = 0

    # <summary>
    # Refresh player status
    # </summary>
    # <param name="x">player position x</param>
    # <param name="y">player position y</param>
    # <param name="dir">player direction</param>
    # <param name="state">player state</param>
    # <param name="score">player score</param>
    # <param name="energy">player energy</param>
    def _resetar_memoria(self):
        self.visitadas = set()
        self.perigosas = set()
        self.paredes = set()
        self.tentativas_pegar = {}
        self.obs = set()
        self.inimigo_a_frente = False
        self.levou_dano = False
        self.tiros_sem_acerto = 0
        self.alerta = 0
        self.ignorar_dano = 0

    def SetStatus(self, x: int, y: int, dir: str, state: str, score: int, energy: int):
        if state != self.state:
            self._resetar_memoria()
        self.SetPlayerPosition(x, y)
        self.dir = dir.lower()
        self.state = state
        self.score = score
        self.energy = energy


    # <summary>
    # Get list of observable adjacent positions
    # </summary>
    # <returns>List of observable adjacent positions</returns>
    def GetCurrentObservableAdjacentPositions(self) -> List[Position]:
        return self.GetObservableAdjacentPositions(self.player)
        
    def GetObservableAdjacentPositions(self, pos):
        ret = []

        ret.append(Position(pos.x - 1, pos.y))
        ret.append(Position(pos.x + 1, pos.y))
        ret.append(Position(pos.x, pos.y - 1))
        ret.append(Position(pos.x, pos.y + 1))

        return ret


    # <summary>
    # Get list of all adjacent positions (including diagonal)
    # </summary>
    # <returns>List of all adjacent positions (including diagonal)</returns>
    def GetAllAdjacentPositions(self):
    
        ret = []

        ret.append(Position(self.player.x - 1, self.player.y - 1))
        ret.append(Position(self.player.x, self.player.y - 1))
        ret.append(Position(self.player.x + 1, self.player.y - 1))

        ret.append(Position(self.player.x - 1, self.player.y))
        ret.append(Position(self.player.x + 1, self.player.y))

        ret.append(Position(self.player.x - 1, self.player.y + 1))
        ret.append(Position(self.player.x, self.player.y + 1))
        ret.append(Position(self.player.x + 1, self.player.y + 1))

        return ret

    def NextPositionAhead(self, steps):
        ret = None
        if self.dir == "north":
            ret = Position(self.player.x, self.player.y - steps)
        elif self.dir == "east":
            ret = Position(self.player.x + steps, self.player.y)
        elif self.dir == "south":
            ret = Position(self.player.x, self.player.y + steps)
        elif self.dir == "west":
            ret = Position(self.player.x - steps, self.player.y)
        return ret

    # <summary>
    # Get next forward position
    # </summary>
    # <returns>next forward position</returns>
    def NextPosition(self) -> Position:
        return self.NextPositionAhead(1)
        
    def NextPosition(self):
    
        ret = None
        
        if self.dir == "north":
            ret = Position(self.player.x, self.player.y - 1)
                
        elif self.dir == "east":
                ret = Position(self.player.x + 1, self.player.y)
                
        elif self.dir == "south":
                ret = Position(self.player.x, self.player.y + 1)
                
        elif self.dir == "west":
                ret = Position(self.player.x - 1, self.player.y)

        return ret
    

    # <summary>
    # Player position
    # </summary>
    # <returns>player position</returns>
    def GetPlayerPosition(self):
        return Position(self.player.x, self.player.y)


    # <summary>
    # Set player position
    # </summary>
    # <param name="x">x position</param>
    # <param name="y">y position</param>
    def SetPlayerPosition(self, x: int, y: int):
        self.player.x = x
        self.player.y = y
    

    # <summary>
    # Observations received
    # </summary>
    # <param name="o">list of observations</param>
    def GetObservations(self, o):
        so_eventos = all(s.strip().lower() in ("hit", "damage") for s in o)
        if not so_eventos:
            self.obs = set()
            self.inimigo_a_frente = False

        for s in o:
            s = s.strip()
            sl = s.lower()

            if sl == "hit":
                self.tiros_sem_acerto = 0
            elif sl == "damage":
                if self.alerta == 0 and self.ignorar_dano == 0:
                    self.alerta = 3
            elif sl.startswith("enemy#") or sl.startswith("eneny#"):
                self.inimigo_a_frente = True
            elif sl in ("blocked", "steps", "breeze", "flash",
                        "bluelight", "redlight", "weaklight", "greenlight"):
                self.obs.add(sl)


    # <summary>
    # No observations received
    # </summary>
    def GetObservationsClean(self):
        self.obs = set()
        self.inimigo_a_frente = False
    

    # <summary>
    # Get Decision
    # </summary>
    # <returns>command string to new decision</returns>
    def _pos(self):
        return (self.player.x, self.player.y)

    def _a_frente(self):
        p = self.NextPosition()
        return (p.x, p.y)

    def _fora_do_mapa(self, c):
        return c[0] < 0 or c[0] >= LARGURA or c[1] < 0 or c[1] >= ALTURA

    def _vizinhos(self):
        x, y = self._pos()
        return [(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)]

    def _bloqueada(self, c):
        return self._fora_do_mapa(c) or c in self.paredes or c in self.perigosas

    def GetDecision(self) -> str:
        decisao = self._decidir()
        print("Decisão:", decisao)
        return decisao

    def _decidir(self) -> str:

        atual = self._pos()
        frente = self._a_frente()
        self.visitadas.add(atual)

        if "blocked" in self.obs:
            self.paredes.add(frente)

        if "breeze" in self.obs or "flash" in self.obs:
            for v in self._vizinhos():
                if v not in self.visitadas:
                    self.perigosas.add(v)
        else:
            for v in self._vizinhos():
                self.perigosas.discard(v)

        # 1) pegar item (ate 2 tentativas por casa)
        if "bluelight" in self.obs or "redlight" in self.obs or "weaklight" in self.obs:
            n = self.tentativas_pegar.get(atual, 0)
            if n < 2:
                self.tentativas_pegar[atual] = n + 1
                if "redlight" in self.obs:
                    return "pegar_powerup"
                return "pegar_ouro"

        # 2) inimigo na mira (para se 6 tiros seguidos nao acertaram)
        if self.inimigo_a_frente:
            self.alerta = 0
            if self.tiros_sem_acerto < 6:
                self.tiros_sem_acerto += 1
                return "atacar"
        else:
            self.tiros_sem_acerto = 0

        # 3) levou dano sem ver inimigo: gira ate 3 vezes e depois segue andando
        if self.ignorar_dano > 0:
            self.ignorar_dano -= 1
        elif self.alerta > 0:
            self.alerta -= 1
            if self.alerta == 0:
                self.ignorar_dano = 6
            return "virar_direita"

        # 4) frente bloqueada ou perigosa
        if self._bloqueada(frente):
            return "virar_direita"

        # 5) explorar
        if frente in self.visitadas and random.random() < 0.4:
            return random.choice(["virar_esquerda", "virar_direita"])

        return "andar"

