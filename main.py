from core.assistant import Assistant

from config.settings import NOME_PADRAO

nome = input("Escolha o nome do seu assistente: ").strip()

if not nome:
    nome = NOME_PADRAO

nexus = Assistant(nome)

nexus.iniciar()