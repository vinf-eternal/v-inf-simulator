# -*- coding: utf-8 -*-
"""
v_inf_simulator/simulator.py — V∞ 文明演化模拟器 (Phase 6)

模拟四大核心机制:
  1. 价值-认同同构 (Value-Identity Isomorphism)
  2. 平台基础设施定理 (Platform Infrastructure Theorem)
  3. 社会认同元范式 (Social Identity Meta-Paradigm)
  4. 动态税率 + M 值调控 + Palace 生命周期 + 跨 Palace 知识迁移

用法:
  python -m v_inf_simulator.simulator
  python -m v_inf_simulator.simulator --agents 500 --steps 300
  python -m v_inf_simulator.simulator --exp1
  python -m v_inf_simulator.simulator --exp2
  v-inf-sim                         # 安装后命令行
"""

import numpy as np
import random
from dataclasses import dataclass, field
from typing import List


# ─── 核心数据结构 ─────────────────────────────────────────────

@dataclass
class Palace:
    """单个 Palace 标签"""
    id: int
    name: str = ""
    memories: List[float] = field(default_factory=list)
    m_convergence: float = 0.5
    ont_self: float = 0.5
    k_dependency: float = 0.3
    is_injected: bool = False
    memory_density: float = 0.0


@dataclass
class Agent:
    """认知主体"""
    id: int
    palaces: List[int] = field(default_factory=list)
    C_ij: np.ndarray = None
    ont_self: float = 1.0
    wealth: float = 0.0
    role: str = "worker"   # worker / creator / investor / ruler


class Platform:
    """三层基础设施平台"""
    def __init__(self, name: str, level: int = 0):
        self.name = name
        self.level = level
        self.coupling_volume = 0.0
        self.tax_rate = 0.0
        self.value = 0.0
        self.controlled_labels = set()


class VInfCivilizationSimulator:
    """V∞ 文明演化全功能模拟器"""

    def __init__(self, n_agents: int = 500, n_palaces: int = 50):
        self.n_agents = n_agents
        self.n_palaces = n_palaces
        self.agents: List[Agent] = []
        self.palaces: List[Palace] = []
        self.platforms: List[Platform] = []
        self.history = {
            "ont_self_total": [],
            "gini": [],
            "platform_value": [],
            "new_palaces_per_step": [],
            "avg_m": [],
        }
        self._init()

    def _init(self):
        for i in range(self.n_palaces):
            self.palaces.append(Palace(id=i, name=f"P_{i}"))
        for i in range(self.n_agents):
            n = np.random.randint(2, 5)
            palaces = np.random.choice(self.n_palaces, size=n, replace=False).tolist()
            C = np.random.uniform(0.2, 0.6, size=(self.n_palaces, self.n_palaces))
            np.fill_diagonal(C, 1.0)
            role = np.random.choice(
                ["worker", "creator", "investor", "ruler"],
                p=[0.6, 0.2, 0.15, 0.05]
            )
            self.agents.append(Agent(
                id=i, palaces=palaces, C_ij=C,
                ont_self=1.0 + len(palaces) * 0.1,
                wealth=1.0, role=role
            ))

    # ─── 角色行为 ──────────────────────────────────────────

    def _act_worker(self, agent: Agent):
        for p in agent.palaces:
            for j in agent.palaces:
                if j != p:
                    agent.C_ij[p][j] = min(0.95, agent.C_ij[p][j] + 0.01)
        agent.wealth += 0.1 * len(agent.palaces)

    def _ensure_c_ij_size(self, agent: Agent, min_size: int):
        """确保智能体的 C_ij 矩阵至少为 min_size x min_size"""
        cur = agent.C_ij.shape[0]
        if min_size > cur:
            new_C = np.pad(agent.C_ij, ((0, min_size - cur), (0, min_size - cur)),
                           mode='constant', constant_values=0.1)
            for i in range(new_C.shape[0]):
                new_C[i][i] = 1.0
            agent.C_ij = new_C

    def _act_creator(self, agent: Agent):
        if random.random() < 0.05:
            new_id = len(self.palaces)
            self.palaces.append(Palace(id=new_id, name=f"P_{new_id}_new"))
            # 确保当前智能体和所有其他智能体的 C_ij 都够大
            for a in self.agents:
                self._ensure_c_ij_size(a, new_id + 1)
            agent.palaces.append(new_id)
            for p in agent.palaces:
                if p != new_id:
                    agent.C_ij[p][new_id] = random.uniform(0.1, 0.3)
                    agent.C_ij[new_id][p] = agent.C_ij[p][new_id]
            agent.wealth += 0.5

    def _act_investor(self, agent: Agent):
        for p in agent.palaces:
            for j in agent.palaces:
                if j != p:
                    agent.C_ij[p][j] = min(0.95, agent.C_ij[p][j] + 0.005)
        agent.wealth += agent.wealth * 0.02

    def _act_ruler(self, agent: Agent):
        for p in agent.palaces:
            self.palaces[p].m_convergence = min(1.0, self.palaces[p].m_convergence + 0.02)
        agent.wealth += 0.3 * len(agent.palaces)

    # ─── M 值调控 ──────────────────────────────────────────

    def auto_m_regulation(self):
        """自动维持 M 值在黄金区间 0.5-0.7
        
        当 M 偏离黄金区间时，系统自动施加负反馈：
          M > 0.7 → 增加跨 Palace 耦合，降低内聚
          M < 0.5 → 增加同 Palace 耦合，提高内聚
        """
        for palace in self.palaces:
            if palace.m_convergence > 0.7:
                # 过度收敛 → 施加扩散压力
                palace.m_convergence *= 0.995
            elif palace.m_convergence < 0.5:
                # 过度发散 → 施加收敛压力
                palace.m_convergence = min(0.7, palace.m_convergence * 1.005)

    # ─── Palace 生命周期管理 ───────────────────────────────

    def palace_lifecycle_management(self):
        """自动淘汰低效 Palace
        
        连续 3 步 ont 增长低于 0.1x 的 Palace 标记为"dying"，
        从所有智能体的 Palace 列表中移除。
        
        返回: 被淘汰的 Palace 数量
        """
        if not hasattr(self, '_palace_ont_history'):
            self._palace_ont_history = {p.id: [] for p in self.palaces}

        # 记录当前每个 Palace 的总 ont
        current = {}
        for p in self.palaces:
            current[p.id] = p.ont_self
        for p_id, val in current.items():
            if p_id not in self._palace_ont_history:
                self._palace_ont_history[p_id] = []
            self._palace_ont_history[p_id].append(val)

        # 检查最近 3 步的增长
        killed = 0
        for palace in list(self.palaces):
            hist = self._palace_ont_history.get(palace.id, [])
            if len(hist) >= 4:
                recent_growth = (hist[-1] / max(0.001, hist[-4]))
                if recent_growth < 1.1:
                    for agent in self.agents:
                        if palace.id in agent.palaces:
                            agent.palaces.remove(palace.id)
                    self.palaces.remove(palace)
                    self._palace_ont_history.pop(palace.id, None)
                    killed += 1
        return killed

    # ─── 跨 Palace 知识迁移 ─────────────────────────────────

    def cross_palace_knowledge_transfer(self):
        """跨 Palace 知识迁移：在保持多样性的同时提升资源利用效率
        
        从高 ont Palace 向低 ont Palace 进行部分耦合转移，
        但每次转移幅度不超过 20%，防止过度同质化。
        """
        if len(self.palaces) < 2:
            return
        sorted_p = sorted(self.palaces, key=lambda p: p.ont_self, reverse=True)
        top_p = sorted_p[:max(1, len(sorted_p) // 3)]
        bottom_p = sorted_p[-max(1, len(sorted_p) // 3):]

        for agent in self.agents:
            top_ids = [p.id for p in top_p if p.id in agent.palaces]
            bottom_ids = [p.id for p in bottom_p if p.id in agent.palaces]
            for t_id in top_ids:
                for b_id in bottom_ids:
                    if t_id != b_id:
                        # 迁移：从 top 向 bottom 转移 5% 耦合强度
                        transfer = agent.C_ij[t_id][b_id] * 0.05
                        agent.C_ij[t_id][b_id] -= transfer
                        agent.C_ij[b_id][t_id] = agent.C_ij[t_id][b_id]

    # ─── 平台税（动态税率）───────────────────────────────────

    def _collect_platform_tax(self):
        """平台征收耦合税，税率随 M 值动态调整
        
        M > 0.7 → 税率降至 5%（抑制垄断）
        M < 0.3 → 税率升至 15%（鼓励收敛）
        其他情况 → 使用 base_tax_rate（默认 10%）
        """
        avg_m = np.mean([p.m_convergence for p in self.palaces]) if self.palaces else 0.5

        for platform in self.platforms:
            # 动态税率调整
            if avg_m > 0.7:
                effective_rate = platform.tax_rate * 0.5  # 降至一半
            elif avg_m < 0.3:
                effective_rate = platform.tax_rate * 1.5  # 升至 1.5 倍
            else:
                effective_rate = platform.tax_rate

            tax = 0.0
            for agent in self.agents:
                for p in agent.palaces:
                    for j in agent.palaces:
                        if j != p and p < agent.C_ij.shape[0] and j < agent.C_ij.shape[0] and agent.C_ij[p][j] > 0.1:
                            tax += agent.C_ij[p][j] * effective_rate
            platform.coupling_volume += tax
            platform.value += tax * 0.3
            total_tax = tax / max(1, len(self.agents))
            for agent in self.agents:
                agent.wealth -= total_tax * 0.01

    # ─── 社会认同更新 ──────────────────────────────────────

    def _compute_ont_self(self):
        total = 0.0
        for agent in self.agents:
            p_ids = agent.palaces
            C_sub = agent.C_ij[np.ix_(p_ids, p_ids)]
            cross = np.sum(C_sub) - len(p_ids)
            ont = len(p_ids) * 0.5 + cross * 0.3
            agent.ont_self = max(0.1, ont)
            total += agent.ont_self
        for i, a1 in enumerate(self.agents):
            for p1 in a1.palaces:
                for j, a2 in enumerate(self.agents):
                    if i >= j:
                        continue
                    for p2 in a2.palaces:
                        if p1 == p2:
                            total += a1.C_ij[p1][p2] * a1.ont_self * a2.ont_self * 0.01
        return total

    def _compute_gini(self):
        w = np.array([a.wealth for a in self.agents])
        w = w[w > 0]
        if len(w) == 0:
            return 0.0
        n = len(w)
        if n == 1 or np.sum(w) == 0:
            return 0.0
        sorted_w = np.sort(w)
        # Gini = (2 * Σ(i * w_i)) / (n * Σ(w_i)) - (n+1)/n
        indices = np.arange(1, n + 1)
        return float((2 * np.sum(indices * sorted_w)) / (n * np.sum(w)) - (n + 1) / n)

    # ─── 主循环 ────────────────────────────────────────────

    def step(self):
        for agent in self.agents:
            if agent.role == "worker":
                self._act_worker(agent)
            elif agent.role == "creator":
                self._act_creator(agent)
            elif agent.role == "investor":
                self._act_investor(agent)
            elif agent.role == "ruler":
                self._act_ruler(agent)

            for p in agent.palaces:
                for j in agent.palaces:
                    if j != p and j < agent.C_ij.shape[0] and p < agent.C_ij.shape[0]:
                        agent.C_ij[p][j] *= 0.995
            for p in agent.palaces:
                if p < len(self.palaces):
                    self.palaces[p].m_convergence = min(1.0,
                        self.palaces[p].m_convergence * 1.001)

        # V∞ Phase 7 新机制
        self.auto_m_regulation()               # M 值黄金区间调控
        killed = self.palace_lifecycle_management()  # 低效 Palace 淘汰
        self.cross_palace_knowledge_transfer()  # 跨 Palace 知识迁移
        self._collect_platform_tax()            # 动态税率平台税

        ont_total = self._compute_ont_self()
        gini = self._compute_gini()
        platform_val = sum(p.value for p in self.platforms)
        new_palaces = sum(1 for p in self.palaces if "new" in p.name)
        m_vals = [self.palaces[p].m_convergence
                  for a in self.agents for p in a.palaces
                  if p < len(self.palaces)]
        avg_m = np.mean(m_vals) if m_vals else 0
        killed_total = killed

        self.history["ont_self_total"].append(ont_total)
        self.history["gini"].append(gini)
        self.history["platform_value"].append(platform_val)
        self.history["new_palaces_per_step"].append(new_palaces)
        self.history["avg_m"].append(avg_m)

        return {
            "ont_self_total": ont_total,
            "gini": gini,
            "platform_value": platform_val,
            "new_palaces": new_palaces,
            "avg_m": avg_m,
            "killed": killed_total,
        }

    def run(self, steps: int = 300):
        print(f"\n{'='*55}")
        print(f"  V\u221e 文明演化模拟器")
        print(f"  智能体: {self.n_agents} | Palace: {self.n_palaces}")
        print(f"  步数: {steps}")
        print(f"{'='*55}")

        for t in range(steps):
            metrics = self.step()
            if t % max(1, steps // 4) == 0 or t == steps - 1:
                print(f"  Step {t:4d}: ont={metrics['ont_self_total']:.2f} "
                      f"gini={metrics['gini']:.4f} plat={metrics['platform_value']:.2f} "
                      f"new={metrics['new_palaces']} M={metrics['avg_m']:.3f}"
                      f" kill={metrics.get('killed', 0)}")

        return self.report()

    def health_score(self):
        """V∞ 文明健康度评估公式
        
        Health = ont * growth * (1 - |M - 0.6|) * (1 - tax_rate/2)
        """
        final = {k: v[-1] for k, v in self.history.items() if v}
        ont = final.get("ont_self_total", 1)
        growth = ont / max(1, self.history["ont_self_total"][0]) if self.history["ont_self_total"] else 1
        avg_m = final.get("avg_m", 0.6)
        tax_rate = np.mean([p.tax_rate for p in self.platforms]) if self.platforms else 0.1
        m_penalty = 1 - abs(avg_m - 0.6)
        tax_penalty = 1 - tax_rate / 2
        return round(ont * growth * m_penalty * tax_penalty, 2)

    def report(self):
        final = {k: v[-1] for k, v in self.history.items() if v}
        growth = (self.history["ont_self_total"][-1] /
                  max(1, self.history["ont_self_total"][0]))
        return {
            "status": "V∞ 恒演化稳态",
            "agents": self.n_agents,
            "total_palaces": len(self.palaces),
            "final_ont_self_total": round(final.get("ont_self_total", 0), 2),
            "growth_rate": round(growth, 2),
            "gini": round(final.get("gini", 0), 4),
            "platform_value": round(final.get("platform_value", 0), 2),
            "new_palaces_created": int(final.get("new_palaces_per_step", 0)),
            "avg_m_convergence": round(final.get("avg_m", 0), 3),
            "health_score": self.health_score(),
            "growth_type": ("exponential" if growth > 2.0
                           else "linear" if growth > 1.0
                           else "decaying"),
        }


# ─── 实验场景 ─────────────────────────────────────────────────

def experiment_centralized_vs_decentralized(steps=50):
    """对比实验：中心化平台垄断 vs V∞ 去中心化"""
    print("\n" + "=" * 55)
    print("  实验 1：中心化平台垄断 vs V∞ 去中心化")
    print("=" * 55)

    sim_a = VInfCivilizationSimulator(n_agents=50, n_palaces=20)
    sim_a.platforms.append(Platform("Monopoly", level=1))
    sim_a.platforms[0].tax_rate = 0.3
    for _ in range(steps):
        sim_a.step()

    sim_b = VInfCivilizationSimulator(n_agents=50, n_palaces=20)
    sim_b.platforms.append(Platform("V∞_Decentralized", level=1))
    sim_b.platforms[0].tax_rate = 0.05
    for t in range(steps):
        sim_b.step()
        if t % 20 == 0 and t < 100:
            for agent in random.sample(sim_b.agents, min(3, len(sim_b.agents))):
                if agent.role == "worker":
                    agent.role = "creator"

    r_a = sim_a.report()
    r_b = sim_b.report()

    print(f"\n  场景 A — 中心化垄断 (税率 30%):")
    print(f"    ont: {r_a['final_ont_self_total']:.2f}  "
          f"增长: {r_a['growth_rate']}x  "
          f"基尼: {r_a['gini']:.4f}")
    print(f"    平台: {r_a['platform_value']:.2f}  "
          f"新标签: {r_a['new_palaces_created']}")

    print(f"\n  场景 B — V∞ 去中心化 (税率 5%):")
    print(f"    ont: {r_b['final_ont_self_total']:.2f}  "
          f"增长: {r_b['growth_rate']}x  "
          f"基尼: {r_b['gini']:.4f}")
    print(f"    平台: {r_b['platform_value']:.2f}  "
          f"新标签: {r_b['new_palaces_created']}")

    advantage = ((r_b['final_ont_self_total'] - r_a['final_ont_self_total'])
                 / max(1, r_a['final_ont_self_total']))
    print(f"\n  V∞ 优势: +{advantage*100:.1f}% ont_self_total")
    print(f"  {'V∞优于中心化' if advantage > 0 else '中心化更优'}")

    return r_a, r_b


def experiment_diversity_vs_monopoly(steps=50):
    """多元 Palace 生态 vs 单一 Palace 垄断"""
    print("\n" + "=" * 55)
    print("  实验 2：多元 Palace 生态 vs 单一 Palace 垄断")
    print("=" * 55)

    sim_a = VInfCivilizationSimulator(n_agents=50, n_palaces=20)
    for p in sim_a.palaces:
        p.m_convergence = random.uniform(0.3, 0.7)
    for _ in range(steps):
        sim_a.step()

    sim_b = VInfCivilizationSimulator(n_agents=50, n_palaces=20)
    for p in sim_b.palaces:
        p.m_convergence = 0.98
    for _ in range(steps):
        sim_b.step()

    r_a = sim_a.report()
    r_b = sim_b.report()

    print(f"\n  场景 A — 多元生态 (M ∈ 0.3-0.7):")
    print(f"    ont: {r_a['final_ont_self_total']:.2f}  "
          f"增长: {r_a['growth_rate']}x  M: {r_a['avg_m_convergence']:.3f}")
    print(f"    新 Palace: {r_a['new_palaces_created']}")

    print(f"\n  场景 B — 单一垄断 (M = 0.98):")
    print(f"    ont: {r_b['final_ont_self_total']:.2f}  "
          f"增长: {r_b['growth_rate']}x  M: {r_b['avg_m_convergence']:.3f}")
    print(f"    新 Palace: {r_b['new_palaces_created']}")

    return r_a, r_b


# ─── 主入口 ───────────────────────────────────────────────────

def main():
    import sys

    agents = 300
    palaces = 30
    steps = 200
    exp = None

    for a in sys.argv[1:]:
        if a.startswith("--agents="):
            agents = int(a.split("=")[1])
        elif a.startswith("--palaces="):
            palaces = int(a.split("=")[1])
        elif a.startswith("--steps="):
            steps = int(a.split("=")[1])
        elif a == "--exp1":
            exp = 1
        elif a == "--exp2":
            exp = 2
        elif a == "--help":
            print("用法: v-inf-sim [--agents=N] [--palaces=N] [--steps=N] [--exp1|--exp2]")
            return

    if exp == 1:
        experiment_centralized_vs_decentralized(steps)
    elif exp == 2:
        experiment_diversity_vs_monopoly(steps)
    else:
        sim = VInfCivilizationSimulator(n_agents=agents, n_palaces=palaces)
        r = sim.run(steps=steps)
        print(f"\n{'='*55}")
        print(f"  演化报告:")
        print(f"    最终 ont_self_total: {r['final_ont_self_total']}")
        print(f"    增长率: {r['growth_rate']}x ({r['growth_type']})")
        print(f"    基尼系数: {r['gini']}")
        print(f"    平台总价值: {r['platform_value']}")
        print(f"    新 Palace 总数: {r['new_palaces_created']}")
        print(f"    平均 M 收敛度: {r['avg_m_convergence']}")
        print(f"    健康度: {r.get('health_score', 'N/A')}")
        print(f"{'='*55}")


if __name__ == "__main__":
    main()
