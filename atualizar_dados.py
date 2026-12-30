import json
import os
from datetime import datetime
from urllib import request, error

API_KEY = os.environ.get("GEMINI_API_KEY")
if not API_KEY:
    raise ValueError("GEMINI_API_KEY não encontrada nas variáveis de ambiente.")

# Lê a estrutura atual do dados.json para manter exatamente os mesmos 9 temas
with open("dados.json", "r", encoding="utf-8") as f:
    dados_atuais = json.load(f)

hoje = datetime.now().strftime("%d/%m/%Y")

prompt = f"""
Você é o editor do painel diário "Cérebro X-Men".
Hoje é {hoje}.
Abaixo está o JSON atual do painel com a estrutura exata dos 9 temas.

Sua tarefa:
1. Atualize os conteúdos (títulos, resumos, KPIs, TL;DR, fato vs análise e lista de notícias) com informações atuais e relevantes para hoje ({hoje}) em cada um dos temas existentes.
2. MANTENHA exatamente as mesmas chaves/estrutura JSON, os mesmos IDs de tema, nomes e cores.
3. Devolva APENAS um JSON válido, sem texto antes, sem texto depois e sem blocos de markdown (```json).
4. Para a primeira notícia de cada tema, escreva um título curto e chamativo (estilo newsletter moderna, despertando curiosidade sem ser sensacionalista ou enganoso).
5. Use linguagem simples, direta e sem jargão técnico, mantendo os links e fontes originais.

JSON atual para usar de base:
{json.dumps(dados_atuais, ensure_ascii=False)}
"""

url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent?key={API_KEY}"

payload = {
    "contents": [{"parts": [{"text": prompt}]}],
    "generationConfig": {
        "temperature": 0.4,
        "responseMimeType": "application/json",
        "maxOutputTokens": 8192,
    },
}

req = request.Request(
    url,
    data=json.dumps(payload).encode("utf-8"),
    headers={"Content-Type": "application/json"},
    method="POST",
)

try:
    with request.urlopen(req, timeout=120) as resp:
        resultado = json.loads(resp.read().decode("utf-8"))
except error.HTTPError as e:
    print("Erro da API:", e.read().decode("utf-8", errors="ignore"))
    raise

texto_resposta = resultado["candidates"][0]["content"]["parts"][0]["text"].strip()

# Limpa eventuais blocos ```json caso o modelo devolva
if texto_resposta.startswith("```"):
    texto_resposta = texto_resposta.split("\n", 1)[1]
if texto_resposta.endswith("```"):
    texto_resposta = texto_resposta.rsplit("```", 1)[0].strip()

novo_json = json.loads(texto_resposta)

with open("dados.json", "w", encoding="utf-8") as f:
    json.dump(novo_json, f, ensure_ascii=False, indent=2)

print(f"dados.json atualizado com sucesso em {hoje}!")
