"""
Zadanie 3: Cykle Eulera i Hamiltona w grafach
==============================================
I:  Euler (alg. A) vs Hamilton-first (alg. B) dla 30% i 70% nasycenia
II: Wszystkie cykle Hamiltona dla 50% nasycenia

Usage: python zad3_benchmark.py
Output: results/zad3_part1.csv, results/zad3_part2.csv
"""
import time, random, csv, os, sys

# ==================== GENEROWANIE GRAFOW ====================

def generate_graph(n, saturation):
    """Generuj spojny graf eulerowski i hamiltonowski.
    1) Cykl Hamiltona 0-1-2-...(n-1)-0 (zapewnia hamiltonowskosc i spojnosc)
    2) Dodaj losowe krawedzie do zadanego nasycenia
    3) Napraw parzyste stopnie (eulerowski = wszystkie stopnie parzyste)
    """
    max_edges = n * (n - 1) // 2
    target = max(int(round(saturation * max_edges)), n)

    adj = [[False] * n for _ in range(n)]
    ham_edges = set()

    # Krok 1: cykl Hamiltona
    for i in range(n):
        j = (i + 1) % n
        adj[i][j] = adj[j][i] = True
        ham_edges.add((min(i, j), max(i, j)))
    edge_count = n

    # Krok 2: dodaj losowe krawedzie
    extras = [(i, j) for i in range(n) for j in range(i + 1, n)
              if (i, j) not in ham_edges]
    random.shuffle(extras)
    for i, j in extras:
        if edge_count >= target:
            break
        adj[i][j] = adj[j][i] = True
        edge_count += 1

    # Krok 3: napraw stopnie na parzyste
    # Zbierz wierzcholki o nieparzystym stopniu i paruj je
    for _ in range(n * 10):
        odd = [v for v in range(n) if sum(adj[v]) % 2 != 0]
        if not odd:
            break
        # Proba sparowania: szukaj pary ktora mozna naprawic
        fixed = False
        for a_idx in range(len(odd)):
            for b_idx in range(a_idx + 1, len(odd)):
                u, v = odd[a_idx], odd[b_idx]
                e = (min(u, v), max(u, v))
                if not adj[u][v]:
                    # Dodaj krawedz - oba staja sie parzyste
                    adj[u][v] = adj[v][u] = True
                    edge_count += 1
                    fixed = True
                    break
                elif e not in ham_edges:
                    # Usun krawedz (nie z cyklu) - oba staja sie parzyste
                    adj[u][v] = adj[v][u] = False
                    edge_count -= 1
                    fixed = True
                    break
            if fixed:
                break
        if not fixed:
            # Ostatnia deska ratunku: dodaj krawedz miedzy dwoma losowymi
            # wierzcholkami o parzystym stopniu, aby stworzyc nowa pare
            # nieparzystych do sparowania z istniejacymi
            u = odd[0]
            for v in range(n):
                if v != u and not adj[u][v]:
                    adj[u][v] = adj[v][u] = True
                    edge_count += 1
                    break

    actual_sat = edge_count / max_edges if max_edges > 0 else 0
    return adj, edge_count, actual_sat


# ==================== ALGORYTM A: CYKL EULERA (Hierholzer) ====================

def euler_cycle(adj, n):
    """Algorytm Hierholzera - znajdowanie cyklu Eulera. O(E)."""
    # Kopia list sasiedztwa
    adj_list = [[] for _ in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            if adj[i][j]:
                adj_list[i].append(j)
                adj_list[j].append(i)

    stack = [0]
    circuit = []
    while stack:
        v = stack[-1]
        if adj_list[v]:
            u = adj_list[v].pop()
            adj_list[u].remove(v)
            stack.append(u)
        else:
            circuit.append(stack.pop())
    return circuit


# ==================== ALGORYTM B: CYKL HAMILTONA (backtracking) ====================

class _Timeout(Exception):
    pass

def hamilton_first(adj, n, timeout=120):
    """Znajdz pierwszy cykl Hamiltona - backtracking z powracaniem."""
    start = time.perf_counter()
    path = [0]
    visited = [False] * n
    visited[0] = True
    calls = [0]

    def bt():
        calls[0] += 1
        if calls[0] % 50000 == 0:
            if time.perf_counter() - start > timeout:
                raise _Timeout()
        if len(path) == n:
            return adj[path[-1]][path[0]]
        last = path[-1]
        for v in range(n):
            if adj[last][v] and not visited[v]:
                path.append(v)
                visited[v] = True
                if bt():
                    return True
                path.pop()
                visited[v] = False
        return False

    try:
        if bt():
            return path, time.perf_counter() - start
    except _Timeout:
        return None, timeout
    return None, time.perf_counter() - start


def hamilton_all(adj, n, timeout=120):
    """Znajdz WSZYSTKIE cykle Hamiltona - pelne przeszukiwanie."""
    start = time.perf_counter()
    path = [0]
    visited = [False] * n
    visited[0] = True
    count = [0]
    calls = [0]

    def bt():
        calls[0] += 1
        if calls[0] % 50000 == 0:
            if time.perf_counter() - start > timeout:
                raise _Timeout()
        if len(path) == n:
            if adj[path[-1]][path[0]]:
                count[0] += 1
            return
        last = path[-1]
        for v in range(1, n):  # od 1 - wierzcholek 0 jest ustalony jako start
            if adj[last][v] and not visited[v]:
                path.append(v)
                visited[v] = True
                bt()
                path.pop()
                visited[v] = False

    try:
        bt()
        return count[0], time.perf_counter() - start, False
    except _Timeout:
        return count[0], timeout, True


# ==================== MAIN ====================

def main():
    random.seed(42)
    os.makedirs('results/charts', exist_ok=True)

    # ============ PART I ============
    sizes_p1 = list(range(5, 20))  # 5..19 = 15 punktow

    print("=" * 60)
    print("  PART I: Euler (A) vs Hamilton-first (B), 30% i 70%")
    print("=" * 60)

    with open('results/zad3_part1.csv', 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['saturation', 'algorithm', 'n', 'time_us'])

        for sat_pct in [30, 70]:
            sat = sat_pct / 100.0
            print(f"\n--- Nasycenie {sat_pct}% ---")
            timed_out_ham = False

            for n in sizes_p1:
                if timed_out_ham:
                    # Euler nadal mierzymy
                    adj, ec, real_sat = generate_graph(n, sat)
                    t0 = time.perf_counter()
                    euler_cycle(adj, n)
                    t_euler = (time.perf_counter() - t0) * 1e6
                    w.writerow([sat_pct, 'euler', n, f'{t_euler:.1f}'])
                    print(f"  n={n}: Euler={t_euler/1000:.1f}ms Hamilton=SKIP")
                    f.flush()
                    continue

                adj, ec, real_sat = generate_graph(n, sat)
                print(f"  n={n} (edges={ec}, sat={real_sat:.0%}): ", end='', flush=True)

                # Euler
                t0 = time.perf_counter()
                euler_cycle(adj, n)
                t_euler = (time.perf_counter() - t0) * 1e6
                w.writerow([sat_pct, 'euler', n, f'{t_euler:.1f}'])
                print(f"Euler={t_euler/1000:.1f}ms ", end='', flush=True)

                # Hamilton first
                _, t_ham_s = hamilton_first(adj, n, timeout=120)
                t_ham = t_ham_s * 1e6
                w.writerow([sat_pct, 'hamilton', n, f'{t_ham:.1f}'])
                f.flush()

                if t_ham_s >= 119:
                    print(f"Hamilton=TIMEOUT")
                    timed_out_ham = True
                else:
                    print(f"Hamilton={t_ham/1000:.1f}ms")

    print("\n>>> Part I saved: results/zad3_part1.csv")

    # ============ PART II ============
    sizes_p2 = list(range(4, 19))  # 4..18 = 15 punktow

    print("\n" + "=" * 60)
    print("  PART II: Wszystkie cykle Hamiltona, 50%")
    print("=" * 60)

    with open('results/zad3_part2.csv', 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['n', 'time_us', 'num_cycles', 'timed_out'])

        for n in sizes_p2:
            adj, ec, real_sat = generate_graph(n, 0.5)
            print(f"  n={n} (edges={ec}, sat={real_sat:.0%}): ", end='', flush=True)

            cnt, t_s, to = hamilton_all(adj, n, timeout=120)
            t_us = t_s * 1e6
            w.writerow([n, f'{t_us:.1f}', cnt, int(to)])
            f.flush()

            if to:
                print(f"TIMEOUT (found {cnt} cycles so far)")
                break
            else:
                print(f"cycles={cnt}, t={t_us/1000:.1f}ms")

    print("\n>>> Part II saved: results/zad3_part2.csv")
    print("\n=== Done! Run: python zad3_plot.py ===")
    return 0

if __name__ == '__main__':
    sys.exit(main())
