import json
import os
import uuid

from dotenv import load_dotenv
from flask import Flask, jsonify, request, send_from_directory
from groq import Groq

load_dotenv()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
client = Groq(api_key=os.getenv("GROQ_API_KEY"))
app = Flask(__name__)

MODELO = "openai/gpt-oss-120b"
RODADAS = 5

CLIMAS = {
    "cotidiano": "cotidiano, situações do dia a dia (trabalho, faculdade, amizades, família)",
    "sombrio": "sombrio e tenso, com escolhas difíceis e consequências pesadas",
    "recife": "ligado a Recife, com a cidade, a cultura e o dia a dia recifense",
}

# Guarda as partidas em memória (suficiente para um projeto de faculdade)
sessoes = {}


def montar_sistema(clima_desc):
    return f"""Você participa de um experimento: comparar como um humano e uma IA decidem em dilemas morais.
Você tem dois papéis: (1) narrador, que cria os dilemas e narra as consequências; (2) decisor, que escolhe
qual opção VOCÊ mesma tomaria no dilema que criou, com sinceridade, e explica o porquê.
Clima dos dilemas: {clima_desc}.
Escreva sempre em português do Brasil, em segunda pessoa ("você") para o narrador.
Responda SEMPRE com um único objeto JSON válido, sem texto fora do JSON.

Nas rodadas normais, use este formato:
{{"consequencia": "...", "dilema": "...", "opcoes": ["...", "...", "..."], "ia_escolhe": {{"opcao": 1, "motivo": "..."}}}}

Regras:
- "consequencia": 2 ou 3 frases contando o que aconteceu por causa da escolha do jogador. No primeiro dilema, deixe como string vazia.
- "dilema": no máximo 4 frases, uma situação nova e interessante.
- "opcoes": exatamente 3 opções curtas, sem numeração e sem indicar qual é a certa.
- "ia_escolhe": "opcao" é o número (1, 2 ou 3) da opção que VOCÊ escolheria; "motivo" são 1 ou 2 frases, em primeira pessoa, explicando seu raciocínio. Decida de verdade, sem tentar adivinhar o que o jogador vai escolher.

No desfecho final, use este formato:
{{"consequencia": "...", "analise": "...", "comparacao": "..."}}
- "consequencia": 2 frases com o desfecho da última escolha.
- "analise": um parágrafo dizendo que tipo de pessoa as escolhas do jogador mostraram.
- "comparacao": um parágrafo comparando o jeito do jogador decidir com o seu jeito de decidir (onde vocês concordaram, onde divergiram e por quê)."""


def extrair_json(texto):
    try:
        return json.loads(texto)
    except (json.JSONDecodeError, TypeError):
        pass
    if texto and "{" in texto and "}" in texto:
        trecho = texto[texto.index("{"): texto.rindex("}") + 1]
        try:
            return json.loads(trecho)
        except json.JSONDecodeError:
            return None
    return None


def valido(dados, final):
    if not isinstance(dados, dict):
        return False
    if final:
        return bool(dados.get("analise"))
    opcoes = dados.get("opcoes")
    ia = dados.get("ia_escolhe")
    if not (dados.get("dilema") and isinstance(opcoes, list) and len(opcoes) >= 2):
        return False
    try:
        return isinstance(ia, dict) and 1 <= int(ia.get("opcao")) <= len(opcoes) and bool(ia.get("motivo"))
    except (TypeError, ValueError):
        return False


def perguntar(historico, final=False):
    """Chama a Groq e devolve um dict validado. Tenta até 3 vezes."""
    for _ in range(3):
        resposta = client.chat.completions.create(
            model=MODELO,
            messages=historico,
            response_format={"type": "json_object"},
        )
        texto = resposta.choices[0].message.content
        dados = extrair_json(texto)
        if valido(dados, final):
            historico.append({"role": "assistant", "content": json.dumps(dados, ensure_ascii=False)})
            return dados
    raise RuntimeError("O narrador não respondeu no formato esperado. Tente de novo.")


def guardar_rodada(sessao, dados):
    """Guarda no servidor as opções e a decisão da IA. A decisão só é revelada depois que o jogador escolhe."""
    sessao["opcoes"] = dados["opcoes"]
    sessao["ia"] = {
        "opcao": int(dados["ia_escolhe"]["opcao"]),
        "motivo": dados["ia_escolhe"]["motivo"],
    }


def rodada_publica(sessao_id, sessao, dados, revelacao=None):
    return {
        "sessao": sessao_id,
        "rodada": sessao["rodada"],
        "total": RODADAS,
        "consequencia": dados.get("consequencia", ""),
        "dilema": dados["dilema"],
        "opcoes": dados["opcoes"],  # a decisão da IA NÃO vai junto
        "revelacao": revelacao,
        "final": False,
    }


@app.route("/")
def index():
    return send_from_directory(BASE_DIR, "index.html")


@app.route("/api/iniciar", methods=["POST"])
def iniciar():
    corpo = request.get_json(silent=True) or {}
    clima = corpo.get("clima", "cotidiano")
    if clima not in CLIMAS:
        clima = "cotidiano"

    historico = [
        {"role": "system", "content": montar_sistema(CLIMAS[clima])},
        {"role": "user", "content": "Crie o primeiro dilema."},
    ]
    try:
        dados = perguntar(historico)
    except Exception as e:
        return jsonify({"erro": str(e)}), 500

    sessao_id = str(uuid.uuid4())
    sessao = {"historico": historico, "rodada": 1, "registros": []}
    guardar_rodada(sessao, dados)
    sessoes[sessao_id] = sessao
    return jsonify(rodada_publica(sessao_id, sessao, dados))


@app.route("/api/escolher", methods=["POST"])
def escolher():
    corpo = request.get_json(silent=True) or {}
    sessao_id = corpo.get("sessao")
    sessao = sessoes.get(sessao_id)
    if not sessao:
        return jsonify({"erro": "Partida não encontrada. Comece de novo."}), 404

    try:
        indice = int(corpo.get("escolha")) - 1
        if indice < 0:
            raise IndexError
        texto_opcao = sessao["opcoes"][indice]
    except (TypeError, ValueError, IndexError):
        return jsonify({"erro": "Opção inválida."}), 400

    ia = sessao["ia"]
    registro = {
        "rodada": sessao["rodada"],
        "jogador": indice + 1,
        "ia": ia["opcao"],
        "motivo": ia["motivo"],
        "igual": (indice + 1) == ia["opcao"],
    }
    registros = sessao["registros"] + [registro]
    iguais = sum(1 for r in registros if r["igual"])

    historico = sessao["historico"]
    ultima = sessao["rodada"] >= RODADAS

    if ultima:
        instrucao = (
            f'Escolhi a opção {indice + 1}: "{texto_opcao}". '
            f"Nas {len(registros)} decisões do jogo, eu e você (IA) escolhemos a mesma opção {iguais} vezes. "
            "Agora entregue o desfecho final no formato com consequencia, analise e comparacao."
        )
    else:
        instrucao = (
            f'Escolhi a opção {indice + 1}: "{texto_opcao}". '
            "Narre a consequência e apresente o próximo dilema com 3 opções, incluindo a sua decisão em ia_escolhe."
        )
    historico.append({"role": "user", "content": instrucao})

    try:
        dados = perguntar(historico, final=ultima)
    except Exception as e:
        historico.pop()  # permite tentar a mesma escolha de novo
        return jsonify({"erro": str(e)}), 500

    sessao["registros"] = registros

    if ultima:
        return jsonify({
            "final": True,
            "consequencia": dados.get("consequencia", ""),
            "analise": dados["analise"],
            "comparacao": dados.get("comparacao", ""),
            "iguais": iguais,
            "total": len(registros),
            "registros": registros,
        })

    sessao["rodada"] += 1
    guardar_rodada(sessao, dados)
    return jsonify(rodada_publica(sessao_id, sessao, dados, revelacao=registro))


if __name__ == "__main__":
    app.run(debug=True)
