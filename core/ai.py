import os
from dotenv import load_dotenv
from groq import Groq

# Carrega as variaveis do arquivo .env
load_dotenv()

# Recupera a chave da API
api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("Chave da API Groq nao encontrada!")

# Cria o cliente de comunicacao com a Groq
client = Groq(api_key=api_key)


def gerar_resposta(prompt, historico, mensagem):

    mensagens = [
        {
            "role": "system",
            "content": prompt
        }
    ]

    mensagens.extend(historico)

    mensagens.append({
        "role": "user",
        "content": mensagem
    })

    resposta = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=mensagens
    )
    
    return {
        "texto": resposta.choices[0].message.content,
        "tokens_entrada": resposta.usage.prompt_tokens,
        "tokens_saida": resposta.usage.completion_tokens,
        "tokens_total": resposta.usage.total_tokens
    }