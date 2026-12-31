import os
import sys
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq


def caminho_configuracao():
    if sys.platform == "win32":
        pasta = Path(os.getenv("APPDATA", Path.home() / "AppData" / "Roaming")) / "NEXUS AI"
    elif sys.platform == "darwin":
        pasta = Path.home() / "Library" / "Application Support" / "NEXUS AI"
    else:
        pasta = Path(os.getenv("XDG_CONFIG_HOME", Path.home() / ".config")) / "nexus-ai"
    return pasta / ".env"


# O arquivo da conta tem prioridade para permitir trocar uma chave rejeitada.
# O .env do projeto serve como fallback ao rodar pelo código-fonte.
load_dotenv(caminho_configuracao())
load_dotenv(Path(__file__).resolve().parent.parent / ".env")


def salvar_chave_api(chave):
    arquivo = caminho_configuracao()
    arquivo.parent.mkdir(parents=True, exist_ok=True)
    arquivo.write_text(f"GROQ_API_KEY={chave}\n", encoding="utf-8")
    if os.name != "nt":
        arquivo.chmod(0o600)


def gerar_resposta(prompt, historico, mensagem):
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError("Configure a chave GROQ_API_KEY para conversar com a Juma.")

    client = Groq(api_key=api_key)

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
        messages=mensagens,
        tools=[{"type": "browser_search"}]
    )
    
    return {
        "texto": resposta.choices[0].message.content,
        "tokens_entrada": resposta.usage.prompt_tokens,
        "tokens_saida": resposta.usage.completion_tokens,
        "tokens_total": resposta.usage.total_tokens
    }
