import itertools
import networkx as nx

def generate_semigroup(generators, limit=5000):
    """Generate numerical semigroup S = <generators>."""
    S = {0}
    changed = True
    while changed:
        changed = False
        new_elements = set()
        for s in S:
            for g in generators:
                if s + g <= limit:
                    new_elements.add(s + g)
        if not new_elements.issubset(S):
            S |= new_elements
            changed = True
    return S

def compute_apery_set(S, m):
    """Compute Apéry set Ap(S, m) = min{s in S : s ≡ r mod m}."""
    return sorted(min(x for x in S if x % m == r) for r in range(m))

def build_apery_graph(apery, S):
    """Build Apéry poset graph."""
    G = nx.Graph()
    G.add_nodes_from(apery)
    for u, v in itertools.combinations(apery, 2):
        if abs(u - v) in S:
            G.add_edge(u, v)
    return G

def closed_neighborhood(G, X):
    """Compute closed neighborhood N[X]."""
    N = set(X)
    for v in X:
        N.update(G.neighbors(v))
    return N

def is_secure_set(G, S_prime):
    """Check if S' is a secure set."""
    nodes_list = list(S_prime)
    for k in range(1, len(nodes_list) + 1):
        for subset in itertools.combinations(nodes_list, k):
            X = set(subset)
            NX = closed_neighborhood(G, X)
            if len(NX & S_prime) < len(NX - S_prime):
                return False
    return True

def security_number(G):
    """Compute security number s(G) and a minimum secure set."""
    V = list(G.nodes())
    for r in range(1, len(V) + 1):
        for subset in itertools.combinations(V, r):
            S_prime = set(subset)
            if is_secure_set(G, S_prime):
                return r, S_prime
    return None, None

def is_allowed_semigroup(gens):
    """Check if semigroup belongs to one of six allowed classes."""
    G = set(gens)
    m = min(G)
    
    # Basic conditions
    if m < 3 or m + 1 not in G:
        return False
    
    # Class (6): <m, m+1, ..., m+x> where max < 2m
    if G == set(range(m, max(G) + 1)) and max(G) < 2 * m:
        return True
    
    # Class (3): <m, m+1, m+4, ..., 2m-1>
    if m + 4 in G and all(x in G for x in range(m + 4, 2 * m)):
        return True
    
    # Classes with q ≥ 1
    for q in range(1, 50):
        # Class (1)
        fam1 = {m, m + 1} | set(range(q * m + q + 1, q * m + m))
        if G == fam1 and m >= q + 2:
            return True
        
        # Class (2)
        fam2 = ({m, m + 1} |
                set(range((q + 1) * m + q + 2, (q + 1) * m + m - q - 2)) |
                {(q + 1) * m + m - 1})
        if G == fam2:
            return True
        
        # Class (4)
        fam4 = {m, m + 1} | set(range(q * m + 2 * q + 2, q * m + m))
        if G == fam4:
            return True
        
        # Class (5)
        fam5 = ({m, m + 1} |
                set(range(q * m + 2 * q + 3, q * m + m)) |
                {(q + 1) * m + q + 2})
        if G == fam5 and m >= 2 * q + 4:
            return True
    
    return False