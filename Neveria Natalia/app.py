import os
from flask import Flask, jsonify, render_template
from supabase import create_client, Client

app = Flask(__name__)
handler = app


SUPABASE_URL = "https://zgvbaggtatcrexbhynfj.supabase.co"
SUPABASE_KEY = "sb_publishable_pfGXPo85nmrF7Ob36j65qQ_hflI5j2p"

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

@app.route('/', methods=['GET'])
def index():
    return render_template('index.html')

@app.route('/ver-inventario', methods=['GET'])
def verinventario():
    return render_template('ver-inventario.html')

#Endpoint para llenar la tabla con el inventario completo
@app.route('/api/datos')
def api_datos():
    try:
        response = supabase.schema('public').table('inventario_neveria').select('*').execute()
        lista = response.data if response.data else []
        return jsonify({"data": lista})
    except Exception as e:
        print("Error en API datos:", str(e))
        return jsonify({"data": [], "error": str(e)}), 500


@app.route('/api/grafica/sucursales')
def api_grafica_sucursales():
    try:
        response = supabase.schema('public').table('inventario_neveria').select('sucursal, ventas_mes').execute()
        data = response.data if response.data else []

        if not data:
            return jsonify({"labels": [], "data": []})

        sucursales = {}
        for row in data:
            s = row.get('sucursal')
            v = row.get('ventas_mes', 0)
            if s:
                sucursales[s] = sucursales.get(s, 0) + v

        return jsonify({
            "labels": list(sucursales.keys()),
            "data": list(sucursales.values())
        })
    except Exception as e:
        print("Error en API gráfica:", str(e))
        return jsonify({"labels": [], "data": [], "error": str(e)}), 500


@app.route('/api/grafica/categorias')
def api_grafica_categorias():
    try:
        response = supabase.schema('public').table('inventario_neveria').select('categoria, ventas_mes').execute()
        data = response.data if response.data else []

        if not data:
            return jsonify({"labels": [], "data": []})

        categorias = {}
        for row in data:
            c = row.get('categoria')
            v = row.get('ventas_mes', 0)
            if c:
                categorias[c] = categorias.get(c, 0) + v

        return jsonify({
            "labels": list(categorias.keys()),
            "data": list(categorias.values())
        })
    except Exception as e:
        print("Error en API categorías:", str(e))
        return jsonify({"labels": [], "data": [], "error": str(e)}), 500


@app.route('/api/stats')
def api_stats():
    try:
        response = supabase.schema('public').table('inventario_neveria').select('ventas_mes', 'stock', 'sucursal', 'sabor').execute()
        data = response.data if response.data else []

        total_productos = len(data)
        if total_productos == 0:
            return jsonify({
                'success': True,
                'total_productos': 0,
                'promedio_stock': 0,
                'sucursales_activas': 0,
                'record_ventas': 0
            })

        todas_ventas = [row['ventas_mes'] for row in data if row.get('ventas_mes') is not None]
        todo_stock = [row['stock'] for row in data if row.get('stock') is not None]
        promedio_stock = round(sum(todo_stock) / total_productos, 1) if todo_stock else 0
        max_ventas = max(todas_ventas) if todas_ventas else 0
        sucursales_unicas = len(set([row['sucursal'] for row in data if row.get('sucursal')]))

        return jsonify({
            'success': True,
            'total_productos': total_productos,
            'promedio_stock': promedio_stock,
            'sucursales_activas': sucursales_unicas,
            'record_ventas': max_ventas
        })
    except Exception as e:
        print("Error en API stats:", str(e))
        return jsonify({'success': False, 'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
