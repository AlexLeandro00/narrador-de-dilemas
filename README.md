## Requisitos

- Python 3.9 ou mais novo (https://www.python.org/downloads/). No instalador do Windows, marque "Add Python to PATH".
- Git (https://git-scm.com/downloads), para baixar o projeto.
- Conexão com a internet (a IA roda na nuvem da Groq e o site carrega as fontes do Google Fonts).
- Uma chave de API gratuita da Groq: https://console.groq.com/keys

## Como rodar

1. Baixe o projeto:

```
git clone https://github.com/AlexLeandro00/narrador-de-dilemas.git
cd narrador-de-dilemas
```

2. Instale as bibliotecas (groq, python-dotenv e flask):

```
pip install -r requirements.txt
```

Se `pip` não for reconhecido, use `python -m pip install -r requirements.txt` (ou `py -m pip ...` no Windows).

3. Crie um arquivo chamado `.env` na pasta do projeto com a sua chave (o arquivo não vai pro GitHub de propósito):

```
GROQ_API_KEY=sua_chave_aqui
```

4. Rode o servidor:

```
python app.py
```

5. Abra http://127.0.0.1:5000 no navegador.

A versão de terminal continua disponível com `python main.py`.