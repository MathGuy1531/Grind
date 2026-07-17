"""
╔══════════════════════════════════════════════════════════════════════════════════╗
║            SINGULARITY ALPHA v3.0 — THE ABSOLUTE ENGINE                        ║
║                                                                                ║
║  v2.0 Engines (7):                                                             ║
║    Takens · Persistent Homology · Sheaf · Ramsey · Morse · Riemann · Spectral  ║
║                                                                                ║
║  v3.0 Countermeasures (4):                                                     ║
║  ▸ COUNTER 1: Rough Path Signatures    (defeats stochastic noise)              ║
║  ▸ COUNTER 2: Persistence Landscapes   (defeats data sparsity)                 ║
║  ▸ COUNTER 3: Monge-Kantorovich OT     (defeats risk blindness)                ║
║  ▸ COUNTER 4: Finsler Friction Metric  (defeats execution friction)            ║
║                                                                                ║
║  ZERO probability. ZERO statistics. Industrial-grade mathematics.              ║
╚══════════════════════════════════════════════════════════════════════════════════╝
"""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from itertools import combinations
import os, time, warnings
warnings.filterwarnings('ignore')
EPS = 1e-12
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
# ═══════════════════════════════════════════════════════════════════════════════
#  MODULE 1: TAKENS DELAY EMBEDDING
# ═══════════════════════════════════════════════════════════════════════════════
class TakensEmbedder:
    """Φ(t) = [x(t), x(t-τ), ..., x(t-(m-1)τ)] ∈ R^m.  m=5, τ=3."""
    def __init__(self, dim=5, tau=3):
        self.dim, self.tau = dim, tau
        self.min_len = dim * tau + 1
    def embed_point(self, s, t=None):
        t = t if t is not None else len(s) - 1
        if t < (self.dim - 1) * self.tau: return None
        return np.array([s[t - i * self.tau] for i in range(self.dim)])
    def embed_window(self, s, ws=12):
        pts = []
        for t in range(max((self.dim - 1) * self.tau, len(s) - ws), len(s)):
            p = self.embed_point(s, t)
            if p is not None: pts.append(p)
        return np.array(pts) if pts else None
# ═══════════════════════════════════════════════════════════════════════════════
#  COUNTER 1: ROUGH PATH SIGNATURES  (Lyons, 1998)
#
#  The path signature S(X) of X: [0,T] → R^d is the sequence of iterated
#  integrals that uniquely characterise the path modulo tree-like pieces:
#
#    S^(k)_{i₁…iₖ} = ∫_{0<t₁<…<tₖ<T} dX^{i₁}_{t₁} ⊗ … ⊗ dX^{iₖ}_{tₖ}
#
#  Computed recursively via Chen's identity.  Truncated at level 3.
#
#  Key: high-frequency noise contributes O(ε) to each signature level,
#  making signatures a natural denoising filter for chaotic / rough data.
# ═══════════════════════════════════════════════════════════════════════════════
class RoughPathSignatureEngine:
    """Truncated path signature up to level 3 via Chen's identity."""
    def compute(self, path):
        """path: (n, d) array treated as a piecewise-linear curve in R^d."""
        if path is None or len(path) < 3:
            return self._z()
        n, d = path.shape
        inc = np.diff(path, axis=0)            # (n-1, d)
        S1 = np.zeros(d)
        S2 = np.zeros((d, d))
        S3 = np.zeros((d, d, d))
        for delta in inc:
            # Update order matters: highest level first (uses old lower levels)
            S3 += (np.einsum('ij,k->ijk', S2, delta) +
                   0.5 * np.einsum('i,j,k->ijk', S1, delta, delta) +
                   np.einsum('i,j,k->ijk', delta, delta, delta) / 6.0)
            S2 += np.outer(S1, delta) + 0.5 * np.outer(delta, delta)
            S1 += delta
        n1 = np.linalg.norm(S1)
        n2 = np.linalg.norm(S2)
        n3 = np.linalg.norm(S3)
        # Antisymmetric part = signed area (rotation / winding)
        A = 0.5 * (S2 - S2.T)
        signed_area = np.linalg.norm(A)
        # Symmetric part = quadratic variation
        Q = 0.5 * (S2 + S2.T)
        quad_var = float(np.trace(Q))
        # Roughness: higher-order energy relative to displacement²
        roughness = n2 / (n1 ** 2 + EPS)
        # Directional bias: S1 alignment with principal eigenvector of Q
        if n1 > EPS:
            eig_vals, eig_vecs = np.linalg.eigh(Q)
            dir_bias = float(np.dot(S1 / n1, eig_vecs[:, -1]))
        else:
            dir_bias = 0.0
        rotation = signed_area / (n1 + EPS)
        return {
            'S1': S1, 'S2': S2, 'S3': S3,
            'norm_1': float(n1), 'norm_2': float(n2), 'norm_3': float(n3),
            'signed_area': float(signed_area), 'quad_variation': quad_var,
            'roughness': float(roughness),
            'directional_bias': dir_bias,
            'rotation': float(rotation),
        }
    @staticmethod
    def _z():
        return dict(S1=None, S2=None, S3=None, norm_1=0, norm_2=0, norm_3=0,
                    signed_area=0, quad_variation=0, roughness=0,
                    directional_bias=0, rotation=0)
# ═══════════════════════════════════════════════════════════════════════════════
#  COUNTER 2: PERSISTENCE LANDSCAPES + STABILITY THEOREM
#
#  Given persistence pairs {(bᵢ, dᵢ)}, the k-th landscape function is:
#
#    λₖ(t) = k-th largest value of { max(0, min(t − bᵢ, dᵢ − t)) }
#
#  Stability Theorem (Cohen-Steiner, Edelsbrunner, Harer 2007):
#    ‖λ(X) − λ(Y)‖_∞  ≤  d_B(Dgm(X), Dgm(Y))
#
#  Small data perturbations → small landscape changes → provably robust.
# ═══════════════════════════════════════════════════════════════════════════════
class PersistenceLandscapeEngine:
    """Persistent homology + persistence landscapes with stability bounds."""
    def compute(self, cloud, n_land=40):
        if cloud is None or len(cloud) < 3:
            return self._z(n_land)
        n = len(cloud)
        D = np.linalg.norm(cloud[:, None] - cloud[None, :], axis=2)
        mx = np.max(D)
        if mx < EPS: return self._z(n_land, beta_0=1)
        # ── Vietoris-Rips filtration via Union-Find ──
        parent, rnk = list(range(n)), [0] * n
        def find(x):
            while parent[x] != x: parent[x] = parent[parent[x]]; x = parent[x]
            return x
        def union(x, y):
            a, b = find(x), find(y)
            if a == b: return False
            if rnk[a] < rnk[b]: a, b = b, a
            parent[b] = a
            if rnk[a] == rnk[b]: rnk[a] += 1
            return True
        edges = sorted((D[i, j], i, j)
                        for i in range(n) for j in range(i + 1, n))
        h0_deaths, h1_births = [], []
        for d_val, i, j in edges:
            if union(i, j): h0_deaths.append(d_val)
            else:           h1_births.append(d_val)
        # H1 deaths via triangle completion
        tri_scales = sorted(max(D[i,j], D[j,k], D[i,k])
                            for i, j, k in combinations(range(n), 3)
                            if max(D[i,j], D[j,k], D[i,k]) <= mx * 0.8)
        h1_pairs = []
        for b in h1_births:
            death = mx
            for ts in tri_scales:
                if ts > b: death = ts; break
            h1_pairs.append((b, death))
        final_uf_p, final_uf_r = list(range(n)), [0] * n
        def find2(x):
            while final_uf_p[x] != x: final_uf_p[x] = final_uf_p[final_uf_p[x]]; x = final_uf_p[x]
            return x
        def union2(x, y):
            a, b = find2(x), find2(y)
            if a == b: return False
            if final_uf_r[a] < final_uf_r[b]: a, b = b, a
            final_uf_p[b] = a
            if final_uf_r[a] == final_uf_r[b]: final_uf_r[a] += 1
            return True
        fs = mx * 0.8
        for dv, i, j in edges:
            if dv <= fs: union2(i, j)
        beta_0 = len(set(find2(i) for i in range(n)))
        beta_1 = len([b for b, d in h1_pairs if b <= fs and d > fs])
        # ── Persistence Landscape ──
        all_pairs = [(0, d) for d in h0_deaths] + h1_pairs
        if not all_pairs:
            return self._z(n_land, beta_0=beta_0)
        t_max = max(d for _, d in all_pairs)
        t_grid = np.linspace(0, t_max, n_land)
        tents = np.zeros((len(all_pairs), n_land))
        for i, (b, d) in enumerate(all_pairs):
            for j, t in enumerate(t_grid):
                tents[i, j] = max(0.0, min(t - b, d - t))
        tents_sorted = np.sort(tents, axis=0)[::-1]
        L1 = tents_sorted[0]
        L2 = tents_sorted[1] if len(tents_sorted) > 1 else np.zeros(n_land)
        land_int = float(np.trapezoid(L1, t_grid))
        land_max = float(np.max(L1))
        return {
            'beta_0': beta_0, 'beta_1': beta_1,
            'landscape_1': L1, 'landscape_2': L2,
            'landscape_integral': land_int, 'landscape_max': land_max,
            'h1_pairs': h1_pairs, 'total_persistence': sum(d - b for b, d in h1_pairs),
        }
    @staticmethod
    def _z(nl=40, beta_0=0):
        return dict(beta_0=beta_0, beta_1=0, landscape_1=np.zeros(nl),
                    landscape_2=np.zeros(nl), landscape_integral=0,
                    landscape_max=0, h1_pairs=[], total_persistence=0)
# ═══════════════════════════════════════════════════════════════════════════════
#  MODULE 3: SHEAF COHOMOLOGY  (Čech complex on delay-embedding presheaf)
# ═══════════════════════════════════════════════════════════════════════════════
class SheafCohomologyEngine:
    """H⁰ = global coherence, H¹ = gluing obstructions → regime breaks."""
    def __init__(self, emb, np_=4, ov=0.5):
        self.emb, self.np_, self.ov = emb, np_, ov
    def compute(self, series):
        n, ml = len(series), self.emb.min_len + 5
        if n < ml * 2: return dict(h0_dim=1, h1_dim=0, obstruction=0, coherence=1.0)
        pl = max(n // 3, ml); step = max(int(pl * (1 - self.ov)), 1)
        patches = [(i * step, min(i * step + pl, n)) for i in range(self.np_)
                   if min(i * step + pl, n) - i * step >= ml]
        if len(patches) < 2: return dict(h0_dim=1, h1_dim=0, obstruction=0, coherence=1.0)
        secs = []
        for s, e in patches:
            c = self.emb.embed_window(series[s:e], ws=8)
            if c is not None and len(c) >= 3:
                mu = np.mean(c, 0); sc = np.max(np.linalg.norm(c - mu, 1)) + EPS
                secs.append((c - mu) / sc)
            else: secs.append(None)
        obs = []
        for i in range(len(patches)):
            for j in range(i + 1, len(patches)):
                if patches[i][1] <= patches[j][0]: continue
                if secs[i] is None or secs[j] is None: continue
                k = min(len(secs[i]), len(secs[j]))
                if k < 3: continue
                Di = np.linalg.norm(secs[i][:k, None] - secs[i][None, :k], axis=2)
                Dj = np.linalg.norm(secs[j][:k, None] - secs[j][None, :k], axis=2)
                obs.append(np.linalg.norm(Di - Dj) / (k + EPS))
        if not obs: return dict(h0_dim=1, h1_dim=0, obstruction=0, coherence=1.0)
        oa = np.array(obs); med = np.median(oa)
        h1 = int(np.sum(oa > med * 2))
        return dict(h0_dim=max(len(patches) - h1, 1), h1_dim=h1,
                    obstruction=float(np.sum(oa)), coherence=float(1 / (1 + np.sum(oa))))
# ═══════════════════════════════════════════════════════════════════════════════
#  MODULE 4: RAMSEY THEORY  (monochromatic cliques in flow-coloured K_n)
# ═══════════════════════════════════════════════════════════════════════════════
class RamseyDetector:
    """R(3,3)=6 guarantees monochromatic triangle in any 2-colouring of K₆."""
    def detect(self, cloud, fd=0):
        if cloud is None or len(cloud) < 3:
            return dict(max_blue=0, max_red=0, order_index=0.0)
        n = len(cloud); f = cloud[:, min(fd, cloud.shape[1] - 1)]
        blue = {(i, j): f[j] > f[i] for i in range(n) for j in range(i + 1, n)}
        def mc(tgt):
            best = 0
            for s in range(n):
                cl = [s]
                for c in range(s + 1, n):
                    if all(blue.get((min(v, c), max(v, c)), False) == tgt for v in cl):
                        cl.append(c)
                best = max(best, len(cl))
            return best
        mb, mr = mc(True), mc(False)
        return dict(max_blue=mb, max_red=mr, order_index=float((mb - mr) / (mb + mr + EPS)))
# ═══════════════════════════════════════════════════════════════════════════════
#  MODULE 5: MORSE THEORY  (critical-point classification via Hessian index)
# ═══════════════════════════════════════════════════════════════════════════════
class MorseAnalyzer:
    """Morse index = # negative Hessian eigenvalues at critical points."""
    def analyze(self, cloud):
        if cloud is None or len(cloud) < 5:
            return dict(morse_index=-1, grad_norm=0, is_critical=False, ctype='unknown')
        d = cloud.shape[1]; f = cloud[:, 0]; g = np.gradient(f); gn = abs(g[-1])
        H = np.zeros((d, d))
        if len(cloud) >= 3:
            for i in range(d):
                H[i, i] = cloud[-1, i] - 2 * cloud[-2, i] + cloud[-3, i]
                for j in range(i + 1, d):
                    di, dj = np.diff(cloud[:, i]), np.diff(cloud[:, j])
                    if len(di) >= 2: H[i, j] = H[j, i] = di[-1] * dj[-1] - di[-2] * dj[-2]
        eigs = np.linalg.eigvalsh(H); mi = int(np.sum(eigs < -EPS))
        ic = gn < np.mean(np.abs(g)) * 0.3
        ct = ('minimum' if mi == 0 else 'maximum' if mi == d else f'saddle_{mi}') if ic else 'regular'
        return dict(morse_index=mi, grad_norm=float(gn), is_critical=ic, ctype=ct)
# ═══════════════════════════════════════════════════════════════════════════════
#  MODULE 6: RIEMANNIAN GEOMETRY  (metric tensor, sectional curvature κ)
# ═══════════════════════════════════════════════════════════════════════════════
class RiemannianEngine:
    """Pullback metric g_ij, Christoffel trace, sectional curvature κ(v∧a)."""
    def compute(self, mpath):
        if mpath is None or len(mpath) < 4: return self._f()
        p = np.array(mpath); d = p.shape[1]
        v = p[-1] - p[-2]; vp = p[-2] - p[-3]; a = v - vp
        g = np.outer(v, v) + EPS * np.eye(d)
        gp = np.outer(vp, vp) + EPS * np.eye(d)
        ct = float(np.trace(np.linalg.pinv(g) @ (g - gp)) / 2)
        vn2, an2, va = np.dot(v, v), np.dot(a, a), np.dot(v, a)
        den = vn2 * an2 - va ** 2; kappa = 0.0
        if abs(den) > EPS and len(p) >= 4:
            ap = vp - (p[-3] - p[-4]); jerk = a - ap
            kappa = float(np.clip((np.dot(jerk, a) - an2 * 0.1) / den, -10, 10))
        return dict(kappa=kappa, ricci=kappa * d * (d - 1), det_g=float(np.linalg.det(g)),
                    geo_dev=-kappa, christoffel=ct, velocity=v, acceleration=a)
    @staticmethod
    def _f():
        return dict(kappa=0, ricci=0, det_g=0, geo_dev=0, christoffel=0,
                    velocity=None, acceleration=None)
# ═══════════════════════════════════════════════════════════════════════════════
#  MODULE 7: SPECTRAL GEOMETRY  (graph Laplacian, Fiedler value λ₁)
# ═══════════════════════════════════════════════════════════════════════════════
class SpectralEngine:
    """k-NN graph Laplacian → λ₁ (algebraic connectivity), Cheeger proxy."""
    def analyze(self, cloud, k=3):
        if cloud is None or len(cloud) < 4:
            return dict(fiedler=0, gap=0, cheeger=0, connectivity=0)
        n = len(cloud); k = min(k, n - 1)
        D = np.linalg.norm(cloud[:, None] - cloud[None, :], axis=2)
        A = np.zeros((n, n))
        for i in range(n):
            for j in np.argsort(D[i])[1:k + 1]: A[i, j] = A[j, i] = 1
        L = np.diag(A.sum(1)) - A; eigs = np.sort(np.linalg.eigvalsh(L))
        f = float(eigs[1]) if n > 1 else 0
        g = float(eigs[2] - eigs[1]) if n > 2 else 0
        return dict(fiedler=f, gap=g, cheeger=f / 2, connectivity=float(f / (eigs[-1] + EPS)))
# ═══════════════════════════════════════════════════════════════════════════════
#  COUNTER 3: MONGE-KANTOROVICH OPTIMAL TRANSPORT
#
#  Wasserstein-1 distance for 1D distributions:
#    W₁(μ, ν) = (1/n) Σᵢ |sort(μ)ᵢ − sort(ν)ᵢ|
#
#  Sliced Wasserstein for d-dimensional distributions:
#    SW₁(μ, ν) = ∫_{S^{d-1}} W₁(θ#μ, θ#ν) dθ
#  approximated by averaging over K random projections.
#
#  The Wasserstein distance between the "current market shape" and a
#  "reference stable shape" gives a smooth, non-statistical risk index.
# ═══════════════════════════════════════════════════════════════════════════════
class OptimalTransportEngine:
    """Sliced Wasserstein distance for manifold risk assessment."""
    def __init__(self, n_proj=20, seed=42):
        self.n_proj = n_proj
        self.seed = seed
    def wasserstein_1d(self, u, v):
        k = min(len(u), len(v))
        return float(np.mean(np.abs(np.sort(u[:k]) - np.sort(v[:k]))))
    def sliced_wasserstein(self, A, B):
        if A is None or B is None or len(A) < 2 or len(B) < 2:
            return 0.0
        d = A.shape[1]
        rng = np.random.RandomState(self.seed)
        dirs = rng.randn(self.n_proj, d)
        dirs /= np.linalg.norm(dirs, axis=1, keepdims=True)
        return float(np.mean([self.wasserstein_1d(A @ th, B @ th) for th in dirs]))
    def compute_risk(self, current, reference):
        """Wasserstein risk: distance from current shape to reference shape."""
        w = self.sliced_wasserstein(current, reference)
        stability = float(np.exp(-w))
        return dict(wasserstein=w, risk_index=float(1 - stability),
                    structural_stability=stability)
# ═══════════════════════════════════════════════════════════════════════════════
#  COUNTER 4: FINSLER GEOMETRY  (direction-dependent friction metric)
#
#  Finsler norm  F(x, v) = √(gᵢⱼ vⁱvʲ) + αᵢ vⁱ
#    where α is a 1-form encoding bid-ask / slippage asymmetry.
#
#  Key: F(x, v) ≠ F(x, −v)  — entering is not the same cost as exiting.
#
#  Randers metric:  F = √(gᵢⱼ vⁱvʲ) + αᵢ vⁱ,  ‖α‖_g < 1.
#    Indicatrix volume ∝ (1 − ‖α‖²)^{−(d+1)/2}  → liquidity proxy.
#
#  Signal: high asymmetry / high friction → avoid execution.
# ═══════════════════════════════════════════════════════════════════════════════
class FinslerFrictionEngine:
    """Randers-type Finsler metric for execution-cost modelling."""
    def compute(self, mpath, riem):
        if mpath is None or len(mpath) < 4 or riem.get('velocity') is None:
            return self._d()
        path = np.array(mpath); d = path.shape[1]; v = riem['velocity']
        vn = np.linalg.norm(v)
        # Volatility proxy: ‖second differences‖
        sd = path[2:] - 2 * path[1:-1] + path[:-2]
        vol = float(np.mean(np.linalg.norm(sd, axis=1))) if len(sd) > 0 else 0.0
        # Friction 1-form α: proportional to volatility, opposing the trend
        inc = np.diff(path, axis=0)
        mu_inc = np.mean(inc, axis=0)
        mu_norm = np.linalg.norm(mu_inc) + EPS
        alpha = -mu_inc * vol / mu_norm     # 1-form
        alpha_n = np.linalg.norm(alpha)
        # Clamp α so ‖α‖ < 1  (Randers condition)
        if alpha_n >= 0.99:
            alpha *= 0.98 / alpha_n
            alpha_n = 0.98
        # Finsler norms: F(x,v) and F(x,−v)
        rn = vn                                    # Riemannian norm
        fwd = max(rn + np.dot(alpha, v), EPS)      # Forward (enter) cost
        bwd = max(rn - np.dot(alpha, v), EPS)      # Backward (exit) cost
        asym = fwd / (bwd + EPS)
        # Indicatrix volume  ∝  (1 − ‖α‖²)^{−(d+1)/2}
        if alpha_n < 1:
            ind_vol = (1.0 - alpha_n ** 2) ** (-(d + 1) / 2.0)
        else:
            ind_vol = 1e6
        # Friction cost: extra fractional cost beyond Riemannian
        friction_cost = (fwd / (rn + EPS)) - 1.0
        return dict(finsler_fwd=float(fwd), finsler_bwd=float(bwd),
                    asymmetry=float(asym), friction_cost=float(friction_cost),
                    indicatrix_vol=float(min(ind_vol, 1e6)),
                    volatility=float(vol), alpha_norm=float(alpha_n))
    @staticmethod
    def _d():
        return dict(finsler_fwd=0, finsler_bwd=0, asymmetry=1, friction_cost=0,
                    indicatrix_vol=1, volatility=0, alpha_norm=0)
# ═══════════════════════════════════════════════════════════════════════════════
#  THE ABSOLUTE ENGINE v3.0
#
#  Functor F: Geom → Act  with 10 sub-signals:
#
#    ┌── v2.0 core ──────────────────────────────────────────┐
#    │  Riemann κ · Sheaf H¹ · Ramsey clique · Morse index  │
#    │  Betti β · Spectral λ₁                               │
#    ├── v3.0 countermeasures ───────────────────────────────┤
#    │  Signature bias · Landscape stability                 │
#    │  Wasserstein risk · Finsler friction                  │
#    └──────────────────────────────────────────────────────-─┘
#                      ↓  weighted sum  ↓
#              { LONG (+1)  HOLD (0)  SHIELD (−1) }
# ═══════════════════════════════════════════════════════════════════════════════
class SingularityAlphaV3:
    """Category-theoretic functor integrating 10 geometric sub-signals."""
    def __init__(self, dim=5, tau=3):
        self.emb       = TakensEmbedder(dim, tau)
        self.sig_eng   = RoughPathSignatureEngine()
        self.ph_eng    = PersistenceLandscapeEngine()
        self.sheaf_eng = SheafCohomologyEngine(self.emb)
        self.ram_eng   = RamseyDetector()
        self.mor_eng   = MorseAnalyzer()
        self.riem_eng  = RiemannianEngine()
        self.spec_eng  = SpectralEngine()
        self.ot_eng    = OptimalTransportEngine()
        self.fins_eng  = FinslerFrictionEngine()
        self.diag      = []           # diagnostic history
        self._prev_cloud = None       # OT reference shape (previous window)
    def calculate_signal(self, series):
        if len(series) < 55: return 0, {}
        # ── 1. Reconstruct manifold ──
        cloud = self.emb.embed_window(series, ws=12)
        if cloud is None or len(cloud) < 5: return 0, {}
        mpath = []
        for i in range(6):
            p = self.emb.embed_point(series, len(series) - 1 - i)
            if p is not None: mpath.append(p)
        mpath = mpath[::-1]
        if len(mpath) < 4: return 0, {}
        # ── 2. Run all engines ──
        sig   = self.sig_eng.compute(cloud)
        topo  = self.ph_eng.compute(cloud)
        sheaf = self.sheaf_eng.compute(series[max(0, len(series) - 80):])
        ram   = self.ram_eng.detect(cloud)
        mor   = self.mor_eng.analyze(cloud)
        riem  = self.riem_eng.compute(mpath)
        spec  = self.spec_eng.analyze(cloud)
        ot    = self.ot_eng.compute_risk(cloud, self._prev_cloud)
        fins  = self.fins_eng.compute(mpath, riem)
        # Update OT reference shape (lagged window)
        self._prev_cloud = cloud.copy()
        # ══════════════════════════════════════════════════════════
        #  STAGE A: DIRECTIONAL SIGNAL  (v2.0 core — 6 engines)
        #  These determine WHICH WAY to trade.
        # ══════════════════════════════════════════════════════════
        s_riem   = float(np.tanh(riem['kappa']))
        b_ratio  = topo['beta_0'] / (topo['beta_1'] + 1)
        s_topo   = float(np.tanh(1 - b_ratio)) if topo['beta_1'] > 0 else -0.3
        s_sheaf  = float(sheaf['coherence'] * 2 - 1)
        s_ramsey = ram['order_index']
        mt = mor['ctype']
        s_morse  = (0.8 if mt == 'minimum' else -0.8 if mt == 'maximum' else
                    0.0 if 'saddle' in mt else 0.3)
        s_spec   = float(np.tanh(spec['fiedler'] - 1))
        directional = (0.25 * s_riem   +
                       0.20 * s_sheaf  +
                       0.20 * s_ramsey +
                       0.15 * s_morse  +
                       0.10 * s_topo   +
                       0.10 * s_spec)
        # ══════════════════════════════════════════════════════════
        #  STAGE B: CONFIDENCE GATE  (v3.0 countermeasures)
        #  These determine HOW MUCH to trust the directional signal.
        #  Each ∈ [0, 1]:  0 = no confidence,  1 = full confidence.
        # ══════════════════════════════════════════════════════════
        # COUNTER 1 — Rough Path: smooth = trustworthy, rough = noisy
        smoothness = max(0, 1 - min(sig['roughness'], 2))   # ∈ [0, 1]
        dir_strength = min(abs(sig['directional_bias']), 1)  # ∈ [0, 1]
        c_sig = 0.5 * smoothness + 0.5 * dir_strength
        # COUNTER 2 — Persistence Landscape: strong features = stable topology
        c_land = float(np.tanh(topo['landscape_max'] * 3))  # saturates near 1
        # COUNTER 3 — Optimal Transport: low Wasserstein = stable structure
        c_ot = ot['structural_stability']                    # already ∈ [0, 1]
        # COUNTER 4 — Finsler: low friction = executable
        fc = max(fins['friction_cost'], 0)
        c_fins = float(np.exp(-fc * 2))                     # ∈ (0, 1]
        # Combined confidence: geometric mean (all must be reasonable)
        confidence = (c_sig * c_land * c_ot * c_fins) ** 0.25
        # Also use signature bias to reinforce direction when confident
        sig_boost = float(np.tanh(sig['directional_bias'] * smoothness * 0.5))
        # ══════════════════════════════════════════════════════════
        #  STAGE C: COMPOSITE FUNCTOR  =  direction × confidence + sig boost
        # ══════════════════════════════════════════════════════════
        composite = directional * (0.6 + 0.4 * confidence) + 0.15 * sig_boost
        # Publish sub-signals for diagnostics
        s_sig  = float(sig_boost)
        s_land = float(c_land * 2 - 1)
        s_ot   = float(c_ot * 2 - 1)
        s_fins = float(c_fins * 2 - 1)
        # ── Natural thresholds ──
        if   composite >  0.15: signal =  1
        elif composite < -0.20: signal = -1
        else:                   signal =  0
        diag = dict(
            composite=float(composite),
            s_riem=s_riem, s_topo=s_topo, s_sheaf=s_sheaf, s_ramsey=s_ramsey,
            s_morse=s_morse, s_spec=s_spec,
            s_sig=s_sig, s_land=s_land, s_ot=s_ot, s_fins=s_fins,
            kappa=riem['kappa'], beta_0=topo['beta_0'], beta_1=topo['beta_1'],
            coherence=sheaf['coherence'], h1_dim=sheaf['h1_dim'],
            order_idx=ram['order_index'], morse_type=mt, fiedler=spec['fiedler'],
            roughness=sig['roughness'], dir_bias=sig['directional_bias'],
            signed_area=sig['signed_area'],
            wasserstein=ot['wasserstein'], ot_stability=ot['structural_stability'],
            landscape_max=topo['landscape_max'], landscape_int=topo['landscape_integral'],
            friction=fins['friction_cost'], asymmetry=fins['asymmetry'],
            alpha_norm=fins['alpha_norm'],
        )
        self.diag.append(diag)
        return signal, diag
# ═══════════════════════════════════════════════════════════════════════════════
#  CHAOTIC DYNAMICAL SYSTEMS
# ═══════════════════════════════════════════════════════════════════════════════
def gen_lorenz(n=2000, dt=0.01):
    x, y, z = 1., 1., 1.; out = []
    for _ in range(n):
        x += 10*(y-x)*dt; y += (x*(28-z)-y)*dt; z += (x*y-8/3*z)*dt
        out.append(x+40)
    return np.array(out)
def gen_rossler(n=2000, dt=0.01):
    x, y, z = 1., 1., 0.; out = []
    for _ in range(n):
        x += (-y-z)*dt; y += (x+0.2*y)*dt; z += (0.2+z*(x-5.7))*dt
        out.append(y+20)
    return np.array(out)
def gen_chen(n=2000, dt=0.002):
    x, y, z = -0.1, 0.5, -0.6; out = []
    for _ in range(n):
        x += 35*(y-x)*dt; y += (-7*x - x*z + 28*y)*dt; z += (x*y - 3*z)*dt
        out.append(x+40)
    return np.array(out)
def gen_regime(n=2000):
    s = n // 4
    raw = np.concatenate([gen_lorenz(s), gen_rossler(s), gen_chen(s), gen_lorenz(s)])
    r = 1 + 0.001 * np.diff(raw) / (np.abs(raw[:-1]) + EPS)
    return np.cumprod(np.concatenate([[100.], np.clip(r, 0.95, 1.05)]))
# ═══════════════════════════════════════════════════════════════════════════════
#  GEOMETRIC BACKTESTER
# ═══════════════════════════════════════════════════════════════════════════════
class Backtester:
    def run(self, market, label="Ω"):
        bot = SingularityAlphaV3()
        eb, em = [100.], [100.]; sigs = []; active = False; ST = 55
        for t in range(ST, len(market)):
            s, _ = bot.calculate_signal(market[:t])
            sigs.append(s)
            ch = np.clip(market[t] / (market[t-1] + EPS), 0.8, 1.2)
            if s == 1:  active = True
            if s == -1: active = False
            eb.append(eb[-1] * (ch if active else 1.0))
            em.append(em[-1] * ch)
        eb, em, sa = np.array(eb), np.array(em), np.array(sigs)
        pk = np.maximum.accumulate(eb); dd = float(np.min(eb / pk - 1))
        pk_m = np.maximum.accumulate(em); dd_m = float(np.min(em / pk_m - 1))
        br = np.diff(eb) / (eb[:-1] + EPS)
        g = np.sum(br[br > 0]); l = abs(np.sum(br[br < 0]))
        return dict(
            label=label, ret_bot=eb[-1]/eb[0], ret_mkt=em[-1]/em[0],
            alpha=eb[-1]/eb[0] - em[-1]/em[0], dd_bot=dd, dd_mkt=dd_m,
            calmar=eb[-1]/eb[0]/(abs(dd)+EPS),
            efficiency=abs(eb[-1]-eb[0])/(np.sum(np.abs(np.diff(eb)))+EPS),
            pf=g/(l+EPS), exposure=float(np.sum(sa==1)/(len(sa)+EPS)),
            segments=int(np.sum(np.diff((sa==1).astype(int))==1)+(1 if len(sa)>0 and sa[0]==1 else 0)),
            eq_bot=eb, eq_mkt=em, signals=sa, diagnostics=bot.diag)
# ═══════════════════════════════════════════════════════════════════════════════
#  ABSOLUTE VISUALIZATION
# ═══════════════════════════════════════════════════════════════════════════════
CY, GR, RD, GD, PU, PK, OR = '#00d4ff','#39FF14','#FF3131','#FFD700','#BF40FF','#FF69B4','#FF8C00'
BG, PN, GI = '#050505', '#0a0a0a', '#1a1a1a'
def _ax(a, t):
    a.set_title(t, fontsize=12, color='white', fontweight='bold', pad=8)
    a.set_facecolor(PN); a.grid(color=GI, alpha=0.4); a.tick_params(colors='#888')
def plot_main(mkt, r, name):
    plt.style.use('dark_background')
    fig = plt.figure(figsize=(24, 22))
    gs = GridSpec(4, 2, figure=fig, hspace=0.38, wspace=0.28)
    eb, em, sg, dg = r['eq_bot'], r['eq_mkt'], r['signals'], r['diagnostics']
    ST = len(mkt) - len(sg)
    # ── Row 0: Market Manifold ──
    ax = fig.add_subplot(gs[0, :])
    ax.plot(mkt, color=CY, lw=0.8, alpha=0.8, label='Market Manifold')
    tr = np.arange(ST, len(mkt))
    if len(tr) == len(sg):
        ax.scatter(tr[sg==1],  mkt[tr[sg==1]],  c=GR, s=6, alpha=.5, zorder=5, label='LONG')
        ax.scatter(tr[sg==-1], mkt[tr[sg==-1]], c=RD, s=6, alpha=.5, zorder=5, label='SHIELD')
    _ax(ax, f'Base Space: {name} Attractor — Signature-Filtered Chaotic Flow')
    ax.legend(loc='upper right', fontsize=10)
    # ── Row 1 Left: Equity ──
    ax2 = fig.add_subplot(gs[1, 0])
    ax2.plot(eb, color=GR, lw=3, label='ABSOLUTE ENGINE v3.0', zorder=5)
    ax2.plot(em, color=RD, lw=1.5, ls='--', label='PASSIVE MARKET', alpha=.8)
    ax2.fill_between(range(len(eb)), eb, em, where=eb>=em, color=GR, alpha=.07)
    ax2.fill_between(range(len(eb)), eb, em, where=eb<em,  color=RD, alpha=.07)
    _ax(ax2, 'Wealth Evolution: Friction-Adjusted Capital Growth')
    ax2.set_ylabel('Equity ($)', color='#aaa'); ax2.legend(loc='upper left', fontsize=10)
    # ── Row 1 Right: All 10 Sub-Signals ──
    ax3 = fig.add_subplot(gs[1, 1])
    if dg:
        ax3.plot([d['composite'] for d in dg], color=GD, lw=1.5, label='Composite', alpha=.9)
        ax3.plot([d['s_sig']     for d in dg], color=OR, lw=.7,  label='Signature',  alpha=.5)
        ax3.plot([d['s_ot']      for d in dg], color=PK, lw=.7,  label='W-Risk',     alpha=.5)
        ax3.plot([d['s_fins']    for d in dg], color=PU, lw=.7,  label='Finsler',    alpha=.5)
        ax3.plot([d['s_riem']    for d in dg], color=CY, lw=.5,  label='Riemann',    alpha=.35)
        ax3.axhline(.15,  color=GR, ls=':', alpha=.35, label='LONG')
        ax3.axhline(-.20, color=RD, ls=':', alpha=.35, label='SHIELD')
        ax3.axhline(0, color='w', alpha=.12)
    _ax(ax3, '10-Signal Functorial Diagnostic Panel')
    ax3.legend(loc='upper right', fontsize=7, ncol=3)
    # ── Row 2 Left: Persistence Landscape ──
    ax4 = fig.add_subplot(gs[2, 0])
    if dg:
        lm = [d['landscape_max'] for d in dg]
        li = [d['landscape_int'] for d in dg]
        ax4.fill_between(range(len(lm)), lm, color=PU, alpha=0.3, label='λ₁ max')
        ax4t = ax4.twinx()
        ax4t.plot(li, color=GD, lw=1, alpha=.8, label='λ₁ integral')
        ax4t.set_ylabel('∫λ₁ dt', color=GD); ax4t.tick_params(axis='y', colors=GD)
        ax4t.legend(loc='upper right', fontsize=9)
        ax4.legend(loc='upper left', fontsize=9)
    _ax(ax4, 'Persistence Landscape: Stability-Guaranteed Topology')
    # ── Row 2 Right: Wasserstein Risk ──
    ax5 = fig.add_subplot(gs[2, 1])
    if dg:
        wd = [d['wasserstein'] for d in dg]
        st = [d['ot_stability'] for d in dg]
        ax5.fill_between(range(len(wd)), wd, color=RD, alpha=.25, label='W₁ Distance')
        ax5t = ax5.twinx()
        ax5t.plot(st, color=GR, lw=1.2, alpha=.8, label='Structural Stability')
        ax5t.set_ylabel('Stability', color=GR); ax5t.tick_params(axis='y', colors=GR)
        ax5t.legend(loc='upper right', fontsize=9)
        ax5.legend(loc='upper left', fontsize=9)
    _ax(ax5, 'Optimal Transport: Wasserstein Risk Monitor')
    # ── Row 3 Left: Metrics ──
    ax6 = fig.add_subplot(gs[3, 0]); ax6.axis('off'); ax6.set_facecolor(PN)
    lines = [
        f"{'='*52}", f"  ABSOLUTE ENGINE — GEOMETRIC REPORT",
        f"  System: {name}", f"{'='*52}", "",
        f"  Total Return (Bot):    {r['ret_bot']:.3f}x",
        f"  Total Return (Market): {r['ret_mkt']:.3f}x",
        f"  Geometric Alpha:       {r['alpha']:+.3f}x", "",
        f"  Max Drawdown (Bot):    {r['dd_bot']*100:.1f}%",
        f"  Max Drawdown (Market): {r['dd_mkt']*100:.1f}%", "",
        f"  Calmar Ratio:          {r['calmar']:.2f}",
        f"  Path Efficiency:       {r['efficiency']:.4f}",
        f"  Profit Factor:         {r['pf']:.2f}",
        f"  Market Exposure:       {r['exposure']*100:.1f}%",
        f"  Active Segments:       {r['segments']}",
    ]
    ax6.text(.05, .95, '\n'.join(lines), transform=ax6.transAxes, fontsize=10,
             color=GR, fontfamily='monospace', va='top',
             bbox=dict(boxstyle='round', facecolor=PN, edgecolor=GR, alpha=.9))
    # ── Row 3 Right: Signature & Friction ──
    ax7 = fig.add_subplot(gs[3, 1])
    if dg:
        rgh = [d['roughness']  for d in dg]
        db  = [d['dir_bias']   for d in dg]
        fc  = [d['friction']   for d in dg]
        asr = [d['asymmetry']  for d in dg]
        ax7.plot(rgh, color=OR, lw=1, alpha=.7, label='Roughness')
        ax7.plot(db,  color=CY, lw=1, alpha=.7, label='Dir. Bias')
        ax7t = ax7.twinx()
        ax7t.plot(fc,  color=RD, lw=1, alpha=.7, label='Friction Cost')
        ax7t.plot(asr, color=PU, lw=.8, alpha=.5, label='Asymmetry')
        ax7t.set_ylabel('Friction / Asymmetry', color=RD)
        ax7t.tick_params(axis='y', colors=RD)
        ax7t.legend(loc='upper right', fontsize=8)
        ax7.legend(loc='upper left', fontsize=8)
    _ax(ax7, 'Rough Path Roughness & Finsler Friction')
    fig.suptitle(
        'SINGULARITY ALPHA v3.0 — THE ABSOLUTE ENGINE\n'
        'Rough Path Signatures · Persistence Landscapes · '
        'Optimal Transport · Finsler Geometry',
        fontsize=16, color=GD, fontweight='bold', y=.995)
    out = os.path.join(SCRIPT_DIR, f'absolute_{name.lower().replace("-","_")}.png')
    plt.savefig(out, dpi=150, bbox_inches='tight', facecolor=BG, edgecolor='none')
    print(f"  >> Saved -> {out}")
    plt.show()
def plot_comparative(all_r):
    plt.style.use('dark_background')
    fig, axes = plt.subplots(2, 2, figsize=(20, 12))
    fig.suptitle('COMPARATIVE: Absolute Engine v3.0 Across Chaotic Systems',
                 fontsize=15, color=GD, fontweight='bold', y=.98)
    cols = [GR, '#00BFFF', PU, GD]
    for idx, (ax, (nm, r)) in enumerate(zip(axes.flat, all_r.items())):
        ax.plot(r['eq_bot'], color=cols[idx%4], lw=2.5,
                label=f'v3.0 ({r["ret_bot"]:.2f}x)')
        ax.plot(r['eq_mkt'], color=RD, lw=1.2, ls='--',
                label=f'Market ({r["ret_mkt"]:.2f}x)')
        ax.fill_between(range(len(r['eq_bot'])), r['eq_bot'], r['eq_mkt'],
                        where=r['eq_bot']>=r['eq_mkt'], color=cols[idx%4], alpha=.06)
        _ax(ax, nm)
        ax.legend(loc='upper left', fontsize=10); ax.set_ylabel('Equity ($)', color='#aaa')
    plt.tight_layout(rect=[0, 0, 1, .95])
    out = os.path.join(SCRIPT_DIR, 'absolute_comparative.png')
    plt.savefig(out, dpi=150, bbox_inches='tight', facecolor=BG, edgecolor='none')
    print(f"  >> Saved -> {out}")
    plt.show()
# ═══════════════════════════════════════════════════════════════════════════════
#  MAIN
# ═══════════════════════════════════════════════════════════════════════════════
def run():
    print()
    print("+" + "="*62 + "+")
    print("|    SINGULARITY ALPHA v3.0 -- THE ABSOLUTE ENGINE             |")
    print("|    Rough Paths + Persistence Landscapes + Optimal Transport  |")
    print("|    + Finsler Friction -- Zero Probability -- Zero Stats      |")
    print("+" + "="*62 + "+")
    print()
    systems = {
        'Lorenz':           gen_lorenz(2000),
        'Rossler':          gen_rossler(2000),
        'Chen':             gen_chen(2000),
        'Regime-Switching': gen_regime(2000),
    }
    bt = Backtester(); all_r = {}; t0g = time.time()
    for nm, mkt in systems.items():
        mkt = np.clip(np.nan_to_num(mkt, nan=40, posinf=100, neginf=10), .01, 5000)
        t0 = time.time()
        print(f"  > Analysing {nm:20s} ({len(mkt)} steps) ... ", end='', flush=True)
        r = bt.run(mkt, label=f"A-{nm}"); all_r[nm] = r
        print(f"done in {time.time()-t0:.1f}s")
        print(f"    +-- Return  {r['ret_bot']:.3f}x  (Market {r['ret_mkt']:.3f}x)")
        print(f"    +-- Alpha   {r['alpha']:+.3f}x   MaxDD {r['dd_bot']*100:.1f}%")
        print(f"    +-- PF {r['pf']:.2f}   Exposure {r['exposure']*100:.0f}%   "
              f"Segments {r['segments']}")
        print()
    print(f"  Total: {time.time()-t0g:.1f}s\n")
    print("  > Generating Absolute Visualisation ...")
    plot_main(systems['Lorenz'], all_r['Lorenz'], 'Lorenz')
    print("  > Generating Comparative ...")
    plot_comparative(all_r)
    print()
    print("=" * 78)
    print("  COMPARATIVE GEOMETRIC ANALYSIS -- ABSOLUTE ENGINE v3.0")
    print("=" * 78)
    print(f"{'System':<20} {'Return':>8} {'Alpha':>8} {'MaxDD':>8} "
          f"{'PF':>6} {'Eff':>8} {'Exp':>6}")
    print("-" * 78)
    for nm, r in all_r.items():
        print(f"{nm:<20} {r['ret_bot']:>7.3f}x {r['alpha']:>+7.3f}x "
              f"{r['dd_bot']*100:>7.1f}% {r['pf']:>5.2f} "
              f"{r['efficiency']:>7.4f} {r['exposure']*100:>5.0f}%")
    print("=" * 78)
    return all_r
if __name__ == "__main__":
    run()
