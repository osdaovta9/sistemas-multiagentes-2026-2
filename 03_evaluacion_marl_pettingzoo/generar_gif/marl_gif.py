# -*- coding: utf-8 -*-
"""Entrena MADDPG guardando puntos de control (pesos del actor) y graba
trayectorias reales en cada uno, para construir un GIF estilo videojuego
retro que muestre la progresión del aprendizaje con etiquetas agente->landmark.
"""
import copy
import time
import numpy as np
import torch
from marl_core import hacer_entorno, dims, MADDPG, BufferReplay, rollout

BASE_SEMILLA_TRAIN = 10_000_000   # mismo offset que el notebook: lejos de SEEDS_EVAL
SEMILLA_DEMO = 777                # semilla fija para grabar trayectorias (no es de evaluación del notebook)
LOCAL_RATIO = 0.5
EPISODIOS = 1400
PUNTOS_CONTROL = [0, 100, 300, 600, 1000, 1399]
device = "cpu"


def entrenar_con_puntos_control():
    env = hacer_entorno(N=3, local_ratio=LOCAL_RATIO, max_cycles=25, terminate_on_success=True)
    env.reset(seed=0)
    agentes, obs_dim, act_dim, estado_dim = dims(env)

    maddpg = MADDPG(len(agentes), obs_dim, act_dim, estado_dim, device, lr=1e-3, tau=0.01, semilla=0)
    buf = BufferReplay(50000, len(agentes), semilla=0)
    rng_ruido = np.random.default_rng(1)

    puntos = {}
    t0 = time.time()
    for ep in range(EPISODIOS):
        if ep in PUNTOS_CONTROL:
            puntos[ep] = [copy.deepcopy(a.state_dict()) for a in maddpg.actores]
            print("  punto de control guardado: episodio %d (t=%.0fs)" % (ep, time.time() - t0))
        ruido = max(0.05, 0.3 * (1 - ep / (EPISODIOS * 0.7)))
        pol = maddpg.politica(ruido_std=ruido, rng=rng_ruido)
        r = rollout(env, pol, semilla=BASE_SEMILLA_TRAIN + ep, agentes=agentes, buffer=buf)
        if len(buf) >= 256:
            for _ in range(8):
                maddpg.actualizar(buf.sample(256, device))
    if (EPISODIOS - 1) not in puntos:
        puntos[EPISODIOS - 1] = [copy.deepcopy(a.state_dict()) for a in maddpg.actores]
        print("  punto de control guardado: episodio %d (final, t=%.0fs)" % (EPISODIOS - 1, time.time() - t0))
    print("Entrenamiento completo en %.1fs" % (time.time() - t0))
    return maddpg, agentes, obs_dim, act_dim, estado_dim, puntos


def grabar_trayectoria(maddpg, state_dicts, agentes, semilla):
    """Carga los pesos de un punto de control y graba UN episodio determinista,
    con posiciones reales de agentes y landmarks (del objeto world, no de la obs)."""
    for a, sd in zip(maddpg.actores, state_dicts):
        a.load_state_dict(sd)
    env = hacer_entorno(N=3, local_ratio=LOCAL_RATIO, max_cycles=25, terminate_on_success=True)
    obs_dict, _ = env.reset(seed=semilla)
    u = env.unwrapped
    n = len(agentes)
    retorno = 0.0
    cuadros = []
    while env.agents:
        obs_list = [obs_dict[a] for a in agentes]
        acciones = maddpg.actuar(obs_list, ruido_std=0.0)
        accion_dict = {a: acciones[i] for i, a in enumerate(agentes)}

        pos_ag = np.array([ag.state.p_pos.copy() for ag in u.world.agents])
        pos_lm = np.array([lm.state.p_pos.copy() for lm in u.world.landmarks])
        dists = np.linalg.norm(pos_ag[:, None, :] - pos_lm[None, :, :], axis=-1)
        asignado = dists.argmin(axis=1)   # landmark más cercano de cada agente, EN ESTE INSTANTE

        obs2_dict, rew_dict, term_dict, trunc_dict, infos = env.step(accion_dict)
        retorno += sum(rew_dict[a] for a in agentes)
        cuadros.append({"pos_ag": pos_ag, "pos_lm": pos_lm, "asignado": asignado, "retorno": retorno})
        obs_dict = obs2_dict
    return cuadros


if __name__ == "__main__":
    maddpg, agentes, obs_dim, act_dim, estado_dim, puntos = entrenar_con_puntos_control()

    paquete = {}
    for ep in sorted(puntos.keys()):
        cuadros = grabar_trayectoria(maddpg, puntos[ep], agentes, SEMILLA_DEMO)
        print("  grabada trayectoria del episodio %d: %d pasos, retorno final %.2f" %
              (ep, len(cuadros), cuadros[-1]["retorno"]))
        for campo in ("pos_ag", "pos_lm", "asignado", "retorno"):
            paquete["ep%d_%s" % (ep, campo)] = np.array([c[campo] for c in cuadros])

    np.savez("trayectorias_demo.npz", **paquete)
    print("Guardado: trayectorias_demo.npz")
    print("Puntos de control:", sorted(puntos.keys()))
