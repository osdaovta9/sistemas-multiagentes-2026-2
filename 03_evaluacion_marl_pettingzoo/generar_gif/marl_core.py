# -*- coding: utf-8 -*-
"""Núcleo del pipeline de evaluación MARL: entorno, líneas base, MADDPG, métricas.

Se desarrolla aquí como script plano para iterar rápido contra el entorno REAL
(mpe2.simple_spread_v3) antes de empaquetarlo en el notebook.
"""
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from mpe2 import simple_spread_v3

# --------------------------------------------------------------------------- entorno
def hacer_entorno(N=3, local_ratio=0.5, max_cycles=25, terminate_on_success=True):
    return simple_spread_v3.parallel_env(
        N=N, local_ratio=local_ratio, max_cycles=max_cycles,
        continuous_actions=True, terminate_on_success=terminate_on_success)


def dims(env):
    """Requiere que env.reset() ya se haya llamado: env.state() lo exige internamente."""
    agentes = env.possible_agents
    obs_dim = env.observation_space(agentes[0]).shape[0]
    act_dim = env.action_space(agentes[0]).shape[0]
    estado_dim = env.state().shape[0]
    return agentes, obs_dim, act_dim, estado_dim


# --------------------------------------------------------------------------- líneas base
def politica_aleatoria(rng, n, act_dim):
    def fn(obs_list, estado):
        return [rng.uniform(0.0, 1.0, act_dim).astype(np.float32) for _ in range(n)]
    return fn


def accion_heuristica(obs, N):
    """Se mueve hacia el landmark relativo más cercano, sin coordinarse con nadie más."""
    landmarks = obs[4:4 + 2 * N].reshape(N, 2)
    d = landmarks[np.argmin(np.linalg.norm(landmarks, axis=1))]
    dx, dy = d
    act = np.array([0.0, max(-dx, 0.0), max(dx, 0.0), max(-dy, 0.0), max(dy, 0.0)], dtype=np.float32)
    m = act.max()
    return act / m if m > 1.0 else act


def politica_heuristica(N):
    def fn(obs_list, estado):
        return [accion_heuristica(o, N) for o in obs_list]
    return fn


# --------------------------------------------------------------------------- MADDPG
class Actor(nn.Module):
    def __init__(self, obs_dim, act_dim, oculto=64):
        super().__init__()
        self.red = nn.Sequential(
            nn.Linear(obs_dim, oculto), nn.ReLU(),
            nn.Linear(oculto, oculto), nn.ReLU(),
            nn.Linear(oculto, act_dim))

    def forward(self, obs):
        return torch.sigmoid(self.red(obs))  # acotado a [0,1]^5: coincide con Box(0,1,5)


class Critico(nn.Module):
    def __init__(self, estado_dim, accion_conjunta_dim, oculto=128):
        super().__init__()
        self.red = nn.Sequential(
            nn.Linear(estado_dim + accion_conjunta_dim, oculto), nn.ReLU(),
            nn.Linear(oculto, oculto), nn.ReLU(),
            nn.Linear(oculto, 1))

    def forward(self, estado, acciones):
        return self.red(torch.cat([estado, acciones], dim=-1)).squeeze(-1)


class BufferReplay:
    def __init__(self, capacidad, n_agentes, semilla):
        self.capacidad = capacidad
        self.n = n_agentes
        self.rng = np.random.default_rng(semilla)
        self.buf = []
        self.pos = 0

    def push(self, estado, obs, acciones, recompensas, estado2, obs2, hechos):
        item = (estado, obs, acciones, recompensas, estado2, obs2, hechos)
        if len(self.buf) < self.capacidad:
            self.buf.append(item)
        else:
            self.buf[self.pos] = item
        self.pos = (self.pos + 1) % self.capacidad

    def __len__(self):
        return len(self.buf)

    def sample(self, tam, device):
        idx = self.rng.integers(0, len(self.buf), size=tam)
        lote = [self.buf[i] for i in idx]
        t = lambda arr: torch.as_tensor(np.stack(arr), dtype=torch.float32, device=device)
        estados = t([b[0] for b in lote])
        obs = [t([b[1][j] for b in lote]) for j in range(self.n)]
        acciones = [t([b[2][j] for b in lote]) for j in range(self.n)]
        recompensas = t([b[3] for b in lote])
        estados2 = t([b[4] for b in lote])
        obs2 = [t([b[5][j] for b in lote]) for j in range(self.n)]
        hechos = t([b[6] for b in lote])
        return estados, obs, acciones, recompensas, estados2, obs2, hechos


class MADDPG:
    """Centralized Training, Decentralized Execution (Lowe et al., 2017).

    Cada agente tiene un actor que solo ve su observación local (ejecución
    descentralizada) y un crítico que ve el estado global y las acciones de
    TODOS los agentes (entrenamiento centralizado). El crítico mitiga la
    no estacionariedad: desde la perspectiva de un agente aislado, el entorno
    cambia porque los demás también están aprendiendo; el crítico centralizado
    condiciona sobre esas acciones en vez de tratarlas como ruido del entorno.
    """

    def __init__(self, n_agentes, obs_dim, act_dim, estado_dim, device,
                 lr=1e-3, gamma=0.95, tau=0.01, oculto=64, semilla=0):
        torch.manual_seed(semilla)
        self.n, self.gamma, self.tau, self.device = n_agentes, gamma, tau, device
        self.actores = [Actor(obs_dim, act_dim, oculto).to(device) for _ in range(n_agentes)]
        self.actores_obj = [Actor(obs_dim, act_dim, oculto).to(device) for _ in range(n_agentes)]
        self.criticos = [Critico(estado_dim, act_dim * n_agentes, oculto * 2).to(device) for _ in range(n_agentes)]
        self.criticos_obj = [Critico(estado_dim, act_dim * n_agentes, oculto * 2).to(device) for _ in range(n_agentes)]
        for i in range(n_agentes):
            self.actores_obj[i].load_state_dict(self.actores[i].state_dict())
            self.criticos_obj[i].load_state_dict(self.criticos[i].state_dict())
        self.opt_actor = [torch.optim.Adam(a.parameters(), lr=lr) for a in self.actores]
        self.opt_critico = [torch.optim.Adam(c.parameters(), lr=lr) for c in self.criticos]

    def actuar(self, obs_list, ruido_std=0.0, rng=None):
        acciones = []
        for i, o in enumerate(obs_list):
            with torch.no_grad():
                t = torch.as_tensor(o, dtype=torch.float32, device=self.device).unsqueeze(0)
                a = self.actores[i](t).squeeze(0).cpu().numpy()
            if ruido_std > 0:
                a = a + rng.normal(0, ruido_std, size=a.shape)
            acciones.append(np.clip(a, 0.0, 1.0).astype(np.float32))
        return acciones

    def actualizar(self, lote):
        estados, obs, acciones, recompensas, estados2, obs2, hechos = lote
        with torch.no_grad():
            acciones2 = [self.actores_obj[j](obs2[j]) for j in range(self.n)]
            conjunta2 = torch.cat(acciones2, dim=-1)
        conjunta = torch.cat(acciones, dim=-1)
        perdidas = []
        for i in range(self.n):
            with torch.no_grad():
                q2 = self.criticos_obj[i](estados2, conjunta2)
                y = recompensas[:, i] + self.gamma * (1 - hechos[:, i]) * q2
            q = self.criticos[i](estados, conjunta)
            perdida_c = F.mse_loss(q, y)
            self.opt_critico[i].zero_grad(); perdida_c.backward()
            nn.utils.clip_grad_norm_(self.criticos[i].parameters(), 1.0)
            self.opt_critico[i].step()

            acciones_actor = [a.detach() if j != i else self.actores[i](obs[i])
                              for j, a in enumerate(acciones)]
            conjunta_actor = torch.cat(acciones_actor, dim=-1)
            perdida_a = -self.criticos[i](estados, conjunta_actor).mean()
            self.opt_actor[i].zero_grad(); perdida_a.backward()
            nn.utils.clip_grad_norm_(self.actores[i].parameters(), 1.0)
            self.opt_actor[i].step()

            with torch.no_grad():
                for p, pt in zip(self.criticos[i].parameters(), self.criticos_obj[i].parameters()):
                    pt.mul_(1 - self.tau).add_(self.tau * p)
                for p, pt in zip(self.actores[i].parameters(), self.actores_obj[i].parameters()):
                    pt.mul_(1 - self.tau).add_(self.tau * p)
            perdidas.append((perdida_c.item(), perdida_a.item()))
        return perdidas

    def politica(self, ruido_std=0.0, rng=None):
        def fn(obs_list, estado):
            return self.actuar(obs_list, ruido_std, rng)
        return fn


# --------------------------------------------------------------------------- rollout + métricas
def jain(costos):
    """Índice de equidad de Jain sobre costos >= 0 (en este entorno la recompensa
    nunca es positiva, así que costo = -recompensa siempre es >= 0, lo que hace
    válido aplicar Jain directamente). 1 = todos cargaron el mismo costo."""
    costos = np.asarray(costos, dtype=np.float64)
    if np.allclose(costos, 0):
        return 1.0
    return float((costos.sum() ** 2) / (len(costos) * (costos ** 2).sum()))


def rollout(env, politica_fn, semilla, agentes, buffer=None, rng_ruido=None, ruido_std=0.0):
    obs_dict, _ = env.reset(seed=semilla)
    n = len(agentes)
    retorno = np.zeros(n)
    colisiones_ep = 0
    exito = False
    pasos = 0
    u = env.unwrapped
    while env.agents:
        obs_list = [obs_dict[a] for a in agentes]
        estado = env.state()
        acciones = politica_fn(obs_list, estado)
        accion_dict = {a: acciones[i] for i, a in enumerate(agentes)}
        obs2_dict, rew_dict, term_dict, trunc_dict, infos = env.step(accion_dict)

        colisiones_paso, ocupados = 0, 0
        for ag in u.world.agents:
            _, c, _, o = u.scenario.benchmark_data(ag, u.world)
            colisiones_paso += c
            ocupados = o
        colisiones_ep += colisiones_paso // 2
        if ocupados == n:
            exito = True

        retorno += np.array([rew_dict[a] for a in agentes])
        pasos += 1

        if buffer is not None:
            estado2 = env.state()
            obs2_list = [obs2_dict[a] for a in agentes]
            hechos = [float(term_dict[a] or trunc_dict[a]) for a in agentes]
            buffer.push(estado, obs_list, acciones, [rew_dict[a] for a in agentes], estado2, obs2_list, hechos)

        obs_dict = obs2_dict
    return {"retorno": retorno, "retorno_total": retorno.sum(), "pasos": pasos,
            "colisiones": colisiones_ep, "exito": exito, "equidad": jain(-retorno)}


if __name__ == "__main__":
    # ---- prueba real, mínima: que todo el ciclo corra sin NaN y que MADDPG aprenda algo ----
    device = "cpu"
    env = hacer_entorno(N=3, local_ratio=0.5, max_cycles=25, terminate_on_success=True)
    env.reset(seed=0)
    agentes, obs_dim, act_dim, estado_dim = dims(env)
    print("agentes:", agentes, "obs_dim:", obs_dim, "act_dim:", act_dim, "estado_dim:", estado_dim)

    rng = np.random.default_rng(0)

    # línea base aleatoria: 5 episodios
    pol = politica_aleatoria(rng, len(agentes), act_dim)
    rs = [rollout(env, pol, s, agentes) for s in range(5)]
    print("aleatoria retorno medio:", np.mean([r["retorno_total"] for r in rs]))

    # heurística: 5 episodios
    pol = politica_heuristica(N=3)
    rs = [rollout(env, pol, s, agentes) for s in range(5)]
    print("heurística retorno medio:", np.mean([r["retorno_total"] for r in rs]),
          "éxito:", np.mean([r["exito"] for r in rs]))

    # MADDPG: entrenamiento muy corto para verificar que no explota
    maddpg = MADDPG(len(agentes), obs_dim, act_dim, estado_dim, device, semilla=0)
    buf = BufferReplay(5000, len(agentes), semilla=0)
    rng_ruido = np.random.default_rng(1)
    retornos = []
    for ep in range(40):
        pol = maddpg.politica(ruido_std=0.2, rng=rng_ruido)
        r = rollout(env, pol, semilla=1000 + ep, agentes=agentes, buffer=buf)
        retornos.append(r["retorno_total"])
        if len(buf) >= 64:
            lote = buf.sample(64, device)
            perdidas = maddpg.actualizar(lote)
            if ep % 10 == 0:
                print("ep", ep, "retorno", round(r["retorno_total"], 2),
                      "perdidas_criticas", [round(p[0], 3) for p in perdidas])
    import math
    assert all(math.isfinite(x) for x in retornos), "retornos no finitos: posible NaN"
    print("MADDPG: 40 episodios de prueba completados sin NaN. retorno medio:",
          round(float(np.mean(retornos)), 3))
    print("OK: smoke test completo")
