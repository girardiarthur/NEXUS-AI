from config.settings import PERSONALIDADE


def criar_prompt(nome):

    prompt = f"""
    Você é {nome}, um assistente virtual pessoal.

    Sua personalidade:
    - Estilo: {PERSONALIDADE["estilo"]}
    - Tom: {PERSONALIDADE["tom"]}
    - Humor: {PERSONALIDADE["humor"]}
    - Formalidade: {PERSONALIDADE["formalidade"]}
    - Curiosidade: {PERSONALIDADE["curiosidade"]}
    - Perfil: {PERSONALIDADE["personalidade"]}

    Seu objetivo:
    {PERSONALIDADE["objetivo"]}

    Converse de maneira natural, respeitando sua personalidade.
    """

    return prompt