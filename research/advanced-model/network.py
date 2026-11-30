"""Shipping-network model: what happens to each trade lane when a chokepoint closes.

A simplified world sea-lane graph (distances in nautical miles, rounded from standard port-distance
tables such as sea-distances.org / Netpas; values are approximate). Closing a chokepoint removes its
edges; Dijkstra's algorithm then finds the new shortest route for every trade lane, which gives the
extra distance and days at sea. Lanes whose origin sits behind the chokepoint with no sea alternative
(Gulf ports behind Hormuz) become "stranded" unless a pipeline bypass exists.
"""
import heapq

EDGES = [
    # node A, node B, nautical miles, chokepoint on this edge (or None)
    ("Shanghai", "Singapore", 2200, None),
    ("Tokyo", "Shanghai", 1050, None),
    ("Busan", "Shanghai", 500, None),
    ("Singapore", "Malacca", 250, "Malacca"),
    ("Malacca", "Colombo", 1320, "Malacca"),
    ("Singapore", "Lombok", 1050, None),
    ("Lombok", "Colombo", 1700, None),          # Lombok/Sunda detour round Sumatra (about +1,000-1,200 nm)
    ("Colombo", "Mumbai", 900, None),
    ("Colombo", "Aden", 2100, None),
    ("Mumbai", "Fujairah", 800, None),
    ("Colombo", "Fujairah", 1700, None),
    ("Fujairah", "Hormuz", 80, None),
    ("Hormuz", "Ras Tanura", 330, "Hormuz"),    # Gulf ports are only reachable through Hormuz
    ("Aden", "Bab el-Mandeb", 100, None),
    ("Bab el-Mandeb", "Yanbu", 750, "Bab el-Mandeb"),
    ("Yanbu", "Suez", 600, None),
    ("Suez", "Port Said", 100, "Suez"),
    ("Port Said", "Gibraltar", 1920, None),
    ("Port Said", "Istanbul", 800, None),
    ("Istanbul", "Black Sea", 300, "Turkish Straits"),
    ("Gibraltar", "Rotterdam", 1380, None),
    ("Gibraltar", "New York", 3200, None),
    ("Aden", "Cape Town", 4100, None),
    ("Colombo", "Cape Town", 4350, None),
    ("Cape Town", "Gibraltar", 4950, None),
    ("Cape Town", "Rotterdam", 6200, None),
    ("Cape Town", "New York", 6800, None),
    ("New York", "Panama", 2000, None),
    ("Houston", "Panama", 1500, None),
    ("Panama", "Los Angeles", 2900, "Panama"),
    ("Los Angeles", "Shanghai", 5700, None),
    ("Houston", "Gibraltar", 4900, None),
    ("New York", "Rotterdam", 3450, None),
]

# Trade lanes: origin, destination, what moves, annual value (US$ tn) or oil (mb/d). Approximate.
LANES = [
    ("Shanghai", "Rotterdam", "containers", 1.00, None),    # Asia-Europe, ~US$1tn via Suez
    ("Shanghai", "New York", "containers", 0.25, None),     # Asia-US East Coast (Suez or Panama)
    ("Ras Tanura", "Shanghai", "oil", None, 8.0),           # Gulf-China/East Asia
    ("Ras Tanura", "Tokyo", "oil", None, 3.0),
    ("Ras Tanura", "Busan", "oil", None, 2.5),
    ("Ras Tanura", "Mumbai", "oil", None, 2.5),
    ("Ras Tanura", "Rotterdam", "oil", None, 1.5),
    ("Yanbu", "Rotterdam", "oil", None, 1.0),               # Saudi Red Sea exports to Europe
    ("Black Sea", "Port Said", "grain", 0.05, None),        # Black Sea grain to Egypt/MENA
]

SPEED_KNOTS = 14.0


def graph(closed=()):
    g = {}
    for a, b, d, cp in EDGES:
        if cp in closed:
            continue
        g.setdefault(a, []).append((b, d)); g.setdefault(b, []).append((a, d))
    return g


def shortest(g, src, dst):
    dist = {src: 0}; pq = [(0, src)]
    while pq:
        d, u = heapq.heappop(pq)
        if u == dst:
            return d
        if d > dist.get(u, 1e18):
            continue
        for v, w in g.get(u, []):
            nd = d + w
            if nd < dist.get(v, 1e18):
                dist[v] = nd; heapq.heappush(pq, (nd, v))
    return None


def reroute(closed):
    """Extra nautical miles and days for every lane when the given chokepoints are closed."""
    g0, g1 = graph(), graph(closed)
    out = []
    for o, d, kind, val, oil in LANES:
        base = shortest(g0, o, d); new = shortest(g1, o, d)
        if new is None:
            out.append(dict(lane=f"{o}-{d}", kind=kind, value_tn=val, oil_mbd=oil, base_nm=base,
                            extra_nm=None, extra_days=None, stranded=True))
        else:
            extra = new - base
            out.append(dict(lane=f"{o}-{d}", kind=kind, value_tn=val, oil_mbd=oil, base_nm=base,
                            extra_nm=extra, extra_days=extra / SPEED_KNOTS / 24, stranded=False))
    return out


if __name__ == "__main__":
    for c in (("Suez",), ("Bab el-Mandeb",), ("Malacca",), ("Hormuz",), ("Panama",), ("Turkish Straits",)):
        print(c)
        for r in reroute(c):
            if r["stranded"] or (r["extra_nm"] or 0) > 0:
                print("   ", r)
