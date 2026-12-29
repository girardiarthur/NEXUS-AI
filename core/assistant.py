import os
from config.settings import NOME_PADRAO, PERSONALIDADE
from core.personality import criar_prompt

class Assistant:

    def __init__(self, name):
        self.name = name
        self.personalidade = PERSONALIDADE
        self.prompt = criar_prompt(self.name)

    def iniciar(self):
        print(f"{self.name}: Sistema iniciado.")
        print(f"Estilo: {self.personalidade['estilo']}")
        print(f"Tom: {self.personalidade['tom']}")
        
        while True:
            mensagem = input("Você: ")
            comando = mensagem.lower().strip()

            if comando == "sair":
                print(f"{self.name}: Encerrando sistema...")
                break

            elif comando == "ajuda":
                self.mostrar_ajuda()

            elif comando == "limpar":
                self.limpar_terminal()

            else:
                resposta = self.responder(mensagem)
                print(f"{self.name}: {resposta}")

    def mostrar_ajuda(self):
        print("\n===== COMANDOS DO NEXUS =====")
        print("ajuda  - Mostra os comandos")
        print("limpar - Limpa o terminal")
        print("sair   - Encerra o assistente")
        print("============================\n")

    def limpar_terminal(self):
        os.system("clear")
    def responder(self, mensagem):

        mensagem = mensagem.lower().strip()

        if mensagem in ["oi", "olá", "ola"]:

            if self.personalidade["humor"]:
                return "E aí! Como posso ajudar? 😎"

            else:
                return "Olá! Como posso ajudar?"

        elif "tudo bem" in mensagem:
            return "Tudo funcionando por aqui! E você?"

        elif "seu nome" in mensagem:
            return f"Meu nome é {self.name}."

        elif "quem é você" in mensagem:
            return "Sou um assistente virtual em desenvolvimento!"

        else:
            return "Ainda não sei responder isso. Estou aprendendo!"