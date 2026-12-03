# Narrador de Dilemas

Jogo de dilemas morais no terminal, narrado por IA. A cada rodada o narrador cria um dilema com 3 opções, você escolhe, e ele conta a consequência da sua escolha e já apresenta o próximo dilema. No final, a IA analisa que tipo de pessoa suas decisões mostraram.

Projeto da disciplina de Inteligência Artificial (ADS).

## Como funciona

- A IA toma decisões narrativas: ela cria os dilemas e decide as consequências de cada escolha.
- O histórico da conversa é enviado a cada rodada, então a IA lembra do que você escolheu antes.
- São 5 rodadas e um desfecho com a análise do seu perfil.

## Tecnologias

- Python
- API da Groq (modelo `openai/gpt-oss-120b`)
- python-dotenv

## Como rodar

1. Instale as dependências:

```
pip install groq python-dotenv
```

2. Crie uma chave em https://console.groq.com/keys
3. Crie um arquivo `.env` na pasta do projeto com:

```
GROQ_API_KEY=sua_chave_aqui
```

4. Rode o jogo:

```
python main.py
```

Para mudar o clima dos dilemas, edite a variável `CLIMA` no `main.py` (cotidiano, sombrio ou recife).

## Autor

Alex  leandro ramos da silva