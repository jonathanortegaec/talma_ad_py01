# -*- coding: utf-8 -*-
"""
Created on Thu Dec 15 15:40:45 2022

@author: dbaquero
"""

import numpy as np
import xpress as xp

D = np.genfromtxt('D.csv',delimiter=';',dtype='int')
S = np.genfromtxt('S.csv',delimiter=';',dtype='int')
H = np.genfromtxt('H.csv',delimiter=';',dtype='int')
VT = np.genfromtxt('VuelosTurnos.csv',delimiter=';',dtype='int')
TP = np.genfromtxt('TurnosPersonas.csv',delimiter=';',dtype='int')
VP = VT @ TP

v = S.shape[0]
p = H.shape[0]
c = D.shape[1]
t = TP.shape[0]

F = np.array([xp.var(vartype=xp.integer, name = 'F_v'+str(i)+'c'+str(j)) 
              for i in range(v) for j in range(c)]).reshape((v,c))
cost = np.arange(c) + 1
cost = cost.reshape((1,len(cost))).repeat(v,axis=0).reshape((v,c))

X = [xp.var(vartype=xp.binary, name = 'X_v'+str(i)+'p'+str(j)+'c'+str(k))
              if H[j,k] != 0 else 0
              for k in range(c) for i in range(v) for j in range(p)]
varList = [i for i in X if isinstance(i, xp.var)]
X = np.array(X).reshape((c,v,p)).transpose(1,2,0)
A = np.matmul(X.sum(axis=2),H)

m = xp.problem(name = 'Asignacion_Diaria')
m.addVariable(varList,F)

#totalCost = xp.Sum(F[i,j] * cost[i,j] for i in range(v) for j in range(c))
totalCost = xp.Sum(F*cost)
m.setObjective(totalCost, sense=xp.minimize)

m.addConstraint(A[i,j] + F[i,j] == D[i,j] for i in range(v) for j in range(c))

for vuelo in range(v):
    for vuelo_p in range(v):
        if S[vuelo,vuelo_p] == 1:
            for persona in range(p):
                for cargo in range(c):
                    if isinstance(X[vuelo,persona,cargo], xp.var) and isinstance(X[vuelo_p,persona,cargo], xp.var):
                        m.addConstraint(X[vuelo,persona,cargo] + X[vuelo_p,persona,cargo] <= 1)
                
for vuelo in range(v):
    for persona in range(p):
        if VP[vuelo,persona] == 0:
            for cargo in range(c):
                m.addConstraint(X[vuelo,persona,cargo]==0)
            
for persona in range(p):
    for cargo in range(c):
        if H[persona,cargo] == 0:
            for vuelo in range(v):
                if isinstance(X[vuelo,persona,cargo], xp.var):
                    m.addConstraint(X[vuelo,persona,cargo]==0)
                
for vuelo in range(v):
    for persona in range(p):
        if isinstance(X[vuelo,persona,cargo], xp.var):
            m.addConstraint(xp.Sum(X[vuelo,persona,cargo] for cargo in range(c))<=1)
                
m.setControl('maxtime', 300)
#m.setControl('outputlog', 0)
m.setControl('miprelstop', 0.0005)
m.solve()

X_sol = m.getSolution(X)
F_sol = m.getSolution(F)
