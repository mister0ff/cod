import hashlib
import time
import random
import string
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

# Configurações de raridade e pesos
RARITY_WEIGHTS = {
    "Comum": 60,
    "Raro": 25,
    "Épico": 10,
    "Lendário": 5
}

# Itens possíveis por raridade
ITEMS_BY_RARITY = {
    "Comum": ["Caixa de Munição", "Kit de Primeiros Socorros", "Moedas de Garena (100)"],
    "Raro": ["Gloove de Esporte", "Skin de Arma: M4A1 - Neon", "Caixa de Suprimentos"],
    "Épico": ["Skin de Personagem: Kelly - Cyber", "Gloove: Dragão de Fogo", "Cofre de Diamantes (20)"],
    "Lendário": ["Skin de Personagem: Alok - DJ Supreme", "Gloove: Falcão Dourado", "Cofre de Diamantes (100)"]
}

def generate_deterministic_code(player_name, timestamp):
    """
    Gera um código determinístico baseado no nome e tempo.
    Isso simula um 'seed' de servidor.
    """
    seed_string = f"{player_name.lower()}-{int(timestamp)}"
    seed = int(hashlib.sha256(seed_string.encode()).hexdigest(), 16)
    
    # Converte o hash em uma sequência de caracteres alfanuméricos
    chars = string.ascii_uppercase + string.digits
    chars = chars.replace("0", "").replace("O", "").replace("1", "").replace("I", "")
    
    code = []
    for _ in range(10):
        seed = (seed * 9301 + 49297) % 233280
        code.append(chars[int(seed / 233280 * len(chars))])
    
    return "".join(code)

def determine_rarity(seed_value):
    """Determina a raridade com base em pesos."""
    total_weight = sum(RARITY_WEIGHTS.values())
    random_point = seed_value % total_weight
    cumulative = 0
    for rarity, weight in RARITY_WEIGHTS.items():
        cumulative += weight
        if random_point < cumulative:
            return rarity
    return "Comum" # Fallback

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/generate', methods=['POST'])
def generate():
    data = request.get_json()
    player_name = data.get('player_name', 'Jogador').strip()
    
    if not player_name:
        return jsonify({"error": "Nome do jogador não pode ser vazio"}), 400
    
    # Limita o nome para evitar abusos
    player_name = player_name[:20]
    
    timestamp = time.time()
    code = generate_deterministic_code(player_name, timestamp)
    
    # Usa o código para determinar a raridade (simulação de sorte)
    seed_value = int(code, 36) if all(c in string.ascii_uppercase + string.digits for c in code) else hash(code)
    rarity = determine_rarity(seed_value)
    
    # Seleciona o item
    item_pool = ITEMS_BY_RARITY[rarity]
    item = random.choice(item_pool)
    
    # Gera um ID de transação fictício
    transaction_id = f"TX-{int(timestamp)}-{hash(code) % 10000}"
    
    response = {
        "code": f"FF-{code}",
        "player_name": player_name,
        "rarity": rarity,
        "item": item,
        "transaction_id": transaction_id,
        "expires_in": 60, # Segundos
        "timestamp": timestamp
    }
    
    return jsonify(response)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
