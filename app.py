import matplotlib
matplotlib.use('Agg')
from flask import Flask, request, jsonify, send_file, render_template
from io import BytesIO
import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
from security_module import (
    generate_semigroup,
    compute_apery_set,
    build_apery_graph,
    security_number,
    is_allowed_semigroup
)

app = Flask(__name__, template_folder='templates', static_folder='static')

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/analyze", methods=["POST"])
def analyze():
    data = request.get_json()
    generators = sorted(set(data.get("generators", [])))

    try:
        m = min(generators)
        
        # Check if semigroup is allowed
        if not is_allowed_semigroup(generators):
            return jsonify({
                "error": "Not one of the six allowed numerical semigroup classes. Allowed classes: <m, m+1, ..., m+x>, <m, m+1, m+4, ..., 2m-1>, and 4 families with q≥1"
            })
        
        S = generate_semigroup(generators)
        apery = compute_apery_set(S, m)
        G = build_apery_graph(apery, S)
        
        s_num, secure_set = security_number(G)
        
        result = {
            "generators": generators,
            "multiplicity": m,
            "apery_set": apery,
            "num_nodes": len(apery),
            "num_edges": G.number_of_edges(),
            "security_number": s_num,
            "secure_set": sorted(secure_set) if secure_set else [],
            "sample_semigroup": sorted(list(S))[:20]
        }
        
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)})

@app.route("/plot", methods=["POST"])
def plot_graph():
    data = request.get_json()
    generators = sorted(set(data.get("generators", [])))

    try:
        m = min(generators)
        S = generate_semigroup(generators)
        apery = compute_apery_set(S, m)
        G = build_apery_graph(apery, S)
        s_num, secure_set = security_number(G)
        
        # Create layout
        pos = nx.spring_layout(G, seed=42)
        
        # Color nodes: secure set in orange, others in lightblue
        node_colors = ['orange' if node in secure_set else 'lightblue' for node in G.nodes()]
        
        plt.figure(figsize=(10, 8))
        
        nx.draw_networkx_nodes(G, pos, node_color=node_colors, node_size=800, edgecolors='black', linewidths=1.5)
        nx.draw_networkx_edges(G, pos, alpha=0.7, edge_color='gray')
        nx.draw_networkx_labels(G, pos, font_size=9, font_weight='bold')
        
        plt.title(f"Apéry Poset Graph for S = <{', '.join(map(str, generators))}>\nSecurity Number s(G) = {s_num}")
        plt.axis('off')
        plt.tight_layout()
        
        buf = BytesIO()
        plt.savefig(buf, format="png", dpi=150)
        plt.close()
        buf.seek(0)
        
        return send_file(buf, mimetype="image/png")
    except Exception as e:
        return jsonify({"error": str(e)})

@app.route("/chatbot", methods=["POST"])
def chatbot():
    data = request.get_json()
    user_msg = data.get("message", "").lower()
    
    if any(word in user_msg for word in ["security", "number", "s(g)"]):
        response = (
            "Security Number s(G):\n"
            "1. Minimum size of a secure set in the graph\n"
            "2. A set S' is secure if for every subset X ⊆ S', |N[X] ∩ S'| ≥ |N[X] \\ S'|\n"
            "3. Measures how well the set can 'defend' its closed neighborhood\n"
            "4. For Apéry poset graphs, it reveals structural properties\n"
            "5. Computed using exact brute-force search"
        )
    
    elif any(word in user_msg for word in ["apery", "apéry"]):
        response = (
            "Apéry Set:\n"
            "1. For a numerical semigroup S with multiplicity m, Ap(S) = {w(0), w(1), ..., w(m-1)}\n"
            "2. w(r) = min{s ∈ S : s ≡ r (mod m)}\n"
            "3. Forms vertices of the Apéry poset graph\n"
            "4. Has exactly m elements\n"
            "5. Critical for understanding semigroup structure"
        )
    
    elif any(word in user_msg for word in ["edge", "edges", "rule"]):
        response = (
            "Edge Rule in Apéry Poset Graph:\n"
            "1. Connect two Apéry elements a and b if |a - b| ∈ S\n"
            "2. Creates a poset structure\n"
            "3. Edges represent differences that lie in the semigroup\n"
            "4. Graph is undirected and simple"
        )
    
    elif any(word in user_msg for word in ["semigroup", "numerical", "class"]):
        response = (
            "Six Allowed Numerical Semigroup Classes:\n"
            "1. <m, m+1, ..., m+x> with max < 2m\n"
            "2. <m, m+1, m+4, ..., 2m-1>\n"
            "3. Family 1: {m, m+1} ∪ [qm+q+1, qm+m)\n"
            "4. Family 2: {m, m+1} ∪ [(q+1)m+q+2, (q+1)m+m-q-2] ∪ {(q+1)m+m-1}\n"
            "5. Family 4: {m, m+1} ∪ [qm+2q+2, qm+m)\n"
            "6. Family 5: {m, m+1} ∪ [qm+2q+3, qm+m) ∪ {(q+1)m+q+2}"
        )
    
    elif any(word in user_msg for word in ["secure", "defense"]):
        response = (
            "Secure Set Definition:\n"
            "1. A set S' ⊆ V is secure if ∀ X ⊆ S', |N[X] ∩ S'| ≥ |N[X] \\ S'|\n"
            "2. The closed neighborhood of X has at least as many vertices from S' as outside\n"
            "3. Think of S' as defenders; any attack on a subset X can be defended\n"
            "4. Security number = minimum cardinality of a secure set"
        )
    
    elif any(word in user_msg for word in ["graph", "structure", "poset"]):
        response = (
            "Apéry Poset Graph Properties:\n"
            "1. Vertices = Apéry set elements\n"
            "2. Edges = {(a,b) | |a-b| ∈ S}\n"
            "3. Undirected graph with poset structure\n"
            "4. Security number measures defensive capability\n"
            "5. Computed exactly for small graphs"
        )
    
    elif any(word in user_msg for word in ["generator", "input"]):
        response = (
            "Generator Requirements:\n"
            "1. Positive coprime integers\n"
            "2. Multiplicity m ≥ 3\n"
            "3. m+1 must be in the semigroup\n"
            "4. Must belong to one of 6 special classes\n"
            "5. Example: <5,6,8> (class 1 with m=5)\n"
            "6. Example: <3,4,7,8> (class 6)"
        )
    
    elif any(word in user_msg for word in ["hi", "hello"]):
        response = "Hello! I can explain Security Numbers, Apéry Sets, Numerical Semigroup classes, and related concepts. What would you like to know?"
    
    else:
        response = (
            "I can explain these topics:\n"
            "1. Security Number s(G)\n"
            "2. Apéry Set and Apéry Poset Graph\n"
            "3. Six allowed numerical semigroup classes\n"
            "4. Secure set definition and properties\n"
            "5. Edge formation rules\n"
            "6. Graph structure and visualization\n"
            "7. Computation algorithms\n\n"
            "Ask me anything about Apéry poset graphs and security numbers!"
        )
    
    return jsonify({"response": response})

if __name__ == "__main__":
    import os
import utils.transport
import utils.session
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)