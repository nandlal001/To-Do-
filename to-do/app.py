from flask import Flask, request, jsonify, send_from_directory
import json
import os
from datetime import datetime

app = Flask(__name__, static_folder='static')
DATA_FILE = 'todos.json'

def load_todos():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, 'r') as f:
        return json.load(f)

def save_todos(todos):
    with open(DATA_FILE, 'w') as f:
        json.dump(todos, f, indent=2)

@app.route('/')
def index():
    return send_from_directory('static', 'index.html')

@app.route('/api/todos', methods=['GET'])
def get_todos():
    todos = load_todos()
    return jsonify(todos)

@app.route('/api/todos', methods=['POST'])
def add_todo():
    data = request.get_json()
    todos = load_todos()
    new_todo = {
        'id': int(datetime.now().timestamp() * 1000),
        'title': data.get('title', '').strip(),
        'completed': False,
        'priority': data.get('priority', 'medium'),
        'created_at': datetime.now().strftime('%Y-%m-%d %H:%M')
    }
    if not new_todo['title']:
        return jsonify({'error': 'Title is required'}), 400
    todos.append(new_todo)
    save_todos(todos)
    return jsonify(new_todo), 201

@app.route('/api/todos/<int:todo_id>', methods=['PUT'])
def update_todo(todo_id):
    data = request.get_json()
    todos = load_todos()
    for todo in todos:
        if todo['id'] == todo_id:
            if 'completed' in data:
                todo['completed'] = data['completed']
            if 'title' in data:
                todo['title'] = data['title']
            if 'priority' in data:
                todo['priority'] = data['priority']
            save_todos(todos)
            return jsonify(todo)
    return jsonify({'error': 'Todo not found'}), 404

@app.route('/api/todos/<int:todo_id>', methods=['DELETE'])
def delete_todo(todo_id):
    todos = load_todos()
    todos = [t for t in todos if t['id'] != todo_id]
    save_todos(todos)
    return jsonify({'message': 'Deleted successfully'})

@app.route('/api/todos/stats', methods=['GET'])
def get_stats():
    todos = load_todos()
    total = len(todos)
    completed = sum(1 for t in todos if t['completed'])
    return jsonify({
        'total': total,
        'completed': completed,
        'pending': total - completed
    })

if __name__ == '__main__':
    os.makedirs('static', exist_ok=True)
    app.run(host='0.0.0.0', debug=False, port=5000)