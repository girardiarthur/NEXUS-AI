import os
from config.settings import PERSONALIDADE
from core.personality import criar_prompt
from core.ai import gerar_resposta
from core.memory import salvar_mensagem, carregar_historico, carregar_memorias

class Assistant:

    def __init__(self, name):
        self.name = name
        self.personalidade = PERSONALIDADE
        self.prompt = criar_prompt(self.name)
        self.historico = carregar_historico()[-10:]
        self.memorias = carregar_memorias()

    def iniciar(self):
        print(f"{self.name}: Sistema iniciado.")
        print(f"Digite uma mensagem.")

        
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
        contexto_memorias = ""

        if self.memorias:
            contexto_memorias = "\n\nInformações importantes sobre o usuário:\n"

            for categoria, informacao in self.memorias:
                contexto_memorias += f"- {categoria}: {informacao}\n"

        resultado = gerar_resposta(
            self.prompt + contexto_memorias,
            self.historico,
            mensagem
        )

        resposta = resultado["texto"]

        salvar_mensagem("user", mensagem)
        salvar_mensagem("assistant", resposta)

        self.historico.append({
            "role": "user",
            "content": mensagem
        })

        self.historico.append({
            "role": "assistant",
            "content": resposta
        })
        
        self.historico = self.historico[-10:]

        print("\n===== USO DE TOKENS =====")
        print(f"Entrada: {resultado['tokens_entrada']}")
        print(f"Saída: {resultado['tokens_saida']}")
        print(f"Total: {resultado['tokens_total']}")
        print("=========================\n")

        return resposta