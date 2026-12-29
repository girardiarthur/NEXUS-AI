
from core.assistant import Assistant
from config.settings import NOME_PADRAO
from core.memory import inicializar_banco
from core.mascote import mostrar_mascote

mostrar_mascote()

inicializar_banco()

nome = input("Escolha o nome do seu assistente: ").strip()

if not nome:
    nome = NOME_PADRAO

nexus = Assistant(nome)
nexus.iniciar()

