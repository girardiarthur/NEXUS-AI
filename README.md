# NEXUS AI

Assistente virtual pessoal executado pelo terminal. O NEXUS conversa usando a API da Groq, mantém um histórico local das mensagens e inclui uma personalidade configurável — por padrão, é a Juma, uma gatinha virtual curiosa e amigável.

## Funcionalidades

- Permite escolher o nome do assistente ao iniciar. Se nenhum nome for informado, usa **Juma**.
- Gera respostas por meio do modelo `openai/gpt-oss-20b`, acessado pela API da Groq.
- Recupera as últimas mensagens salvas para dar contexto à conversa.
- Armazena mensagens e memórias em um banco de dados SQLite local.
- Exibe a contagem de tokens de entrada, saída e total após cada resposta.
- Oferece os comandos `ajuda`, `limpar` e `sair`.

## Requisitos

- Python 3.10 ou superior.
- Uma chave de API da Groq.
- Pacotes Python `groq` e `python-dotenv`.

## Instalação e configuração

1. A partir da raiz do projeto, crie e ative um ambiente virtual (opcional, mas recomendado):

   ```bash
   python -m venv .venv
   source .venv/bin/activate
   ```

   No Windows, ative com `.venv\Scripts\activate`.

2. Instale as dependências:

   ```bash
   pip install groq python-dotenv
   ```

3. Crie um arquivo `.env` na raiz do projeto e adicione sua chave:

   ```env
   GROQ_API_KEY=sua_chave_da_groq
   ```

   Mantenha esse arquivo privado; ele não deve ser enviado ao repositório.

## Como executar

Na raiz do projeto, rode:

```bash
python main.py
```

Informe um nome para o assistente ou pressione Enter para usar o nome padrão. Em seguida, digite mensagens no terminal. Use `ajuda` para ver os comandos disponíveis e `sair` para encerrar.

## Estrutura do projeto

```text
.
├── config/
│   └── settings.py       # Nome padrão e configurações de personalidade
├── core/
│   ├── ai.py             # Integração com a API da Groq
│   ├── assistant.py      # Fluxo da conversa e comandos do terminal
│   ├── memory.py         # Persistência de mensagens e memórias em SQLite
│   └── personality.py    # Criação do prompt de personalidade
├── data/                 # Banco nexus.db, criado na inicialização
├── main.py               # Ponto de entrada
└── requirements.txt      # Arquivo de dependências
```

O arquivo `requirements.txt` está vazio atualmente. Por isso, os pacotes necessários são listados no comando de instalação acima.

## Dados locais

Na primeira execução, o programa cria `data/nexus.db` com tabelas para mensagens e memórias. O histórico de mensagens é persistido entre execuções; a conversa enviada ao modelo usa até as dez mensagens mais recentes. O código também consegue carregar memórias categorizadas do banco para incluí-las no contexto do assistente.
