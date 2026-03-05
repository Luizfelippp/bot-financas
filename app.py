from flask import Flask, render_template, request, jsonify
from expense_manager import ExpenseAI
import os

# Define a pasta de templates como a pasta atual para encontrar o index.html
template_dir = os.path.abspath(os.path.dirname(__file__))
app = Flask(__name__, template_folder=template_dir)

manager = ExpenseAI()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/expenses', methods=['GET'])
def get_expenses():
    # Retorna a lista ordenada por data
    sorted_expenses = sorted(manager.expenses, key=lambda x: x['timestamp'], reverse=True)
    return jsonify(sorted_expenses)

@app.route('/api/totals', methods=['GET'])
def get_totals():
    totals = manager.api_get_totals()
    return jsonify(totals)

@app.route('/api/add', methods=['POST'])
def add_expense():
    data = request.json
    try:
        amount = float(data.get('amount'))
        description = data.get('description')
        manager.api_add_expense(amount, description)
        return jsonify({"success": True, "message": "Gasto adicionado!"})
    except ValueError:
        return jsonify({"success": False, "message": "Valor inválido"}), 400

@app.route('/api/delete', methods=['POST'])
def delete_expense():
    data = request.json
    index = data.get('index')
    if index is not None:
        manager.api_delete_expense(int(index))
        return jsonify({"success": True})
    return jsonify({"success": False}), 400

if __name__ == '__main__':
    print("Servidor rodando! Acesse: http://127.0.0.1:5000")
    app.run(debug=True)