import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

MODELO = "openai/gpt-oss-120b"
OPCOES = {"1": "cotidiano", "2": "sombrio", "3": "ligado a Recife (cidade, cultura e dia a dia recifense)"}

print("Escolha o clima do jogo:")
print("1 - Cotidiano")
print("2 - Sombrio")
print("3 - Recife")

escolha_clima = input("Clima (1, 2 ou 3): ").strip()
CLIMA = OPCOES.get(escolha_clima, "cotidiano")
print()
RODADAS = 5

sistema = f"""Você é um narrador de dilemas morais. Clima: {CLIMA}.
Sempre escreva em português do Brasil.
Cada dilema tem no máximo 4 frases e exatamente 3 opções numeradas 1, 2 e 3.
Quando o jogador escolher, narre a consequência e depois apresente o próximo dilema."""

historico = [
    {"role": "system", "content": sistema},
    {"role": "user", "content": "Crie o primeiro dilema."},
]


def perguntar():
    r = client.chat.completions.create(model=MODELO, messages=historico)
    texto = r.choices[0].message.content
    historico.append({"role": "assistant", "content": texto})
    return texto


print(perguntar())

for rodada in range(1, RODADAS):
    escolha = input("\nSua escolha (1, 2 ou 3): ").strip()
    historico.append({
        "role": "user",
        "content": f"Escolhi a opção {escolha}. Narre a consequência em 2 ou 3 frases e depois apresente o próximo dilema com 3 opções.",
    })
    print("\n" + perguntar())

escolha = input("\nSua escolha final (1, 2 ou 3): ").strip()
historico.append({
    "role": "user",
    "content": f"Escolhi a opção {escolha}. Narre a consequência final em 2 frases. Depois, em um parágrafo, diga que tipo de pessoa minhas escolhas mostraram ao longo do jogo.",
})
print("\n" + perguntar())