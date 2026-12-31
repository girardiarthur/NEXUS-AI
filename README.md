# NEXUS AI

Assistente virtual pessoal com interface de pet para desktop e versão de terminal. A Juma conversa pela API da Groq, pode pesquisar na web e mantém o histórico local em SQLite.

## Funcionalidades

- Mascote animado e arrastável na área de trabalho; clicar nele abre o chat.
- Chat com controles para voltar ao pet ou minimizar para a bandeja do sistema.
- Escolha do nome do assistente ao iniciar.
- Histórico local em SQLite, com as dez mensagens mais recentes enviadas como contexto.
- Texto das respostas selecionável, botão para copiar e exportação em PDF, DOCX ou TXT.
- Busca na web disponível para perguntas sobre informações atuais.
- Interface de terminal em `main.py`.

## Requisitos

- Python 3.10 ou superior.
- Git.
- Uma chave de API da Groq para conversar.

## Instalação pelo repositório

Cada computador precisa de Python, das dependências do projeto e da própria chave da Groq. O NEXUS não inclui a chave no repositório.

### Windows 10 ou posterior

1. Instale Python 3.10+ e Git.
2. Abra PowerShell e clone o projeto:

   ```powershell
   git clone https://github.com/girardiarthur/NEXUS-AI.git nexus-ai
   cd nexus-ai
   ```

3. Crie o ambiente virtual e instale as dependências:

   ```powershell
   py -3 -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

4. Crie e edite o arquivo de chave:

   ```powershell
   Copy-Item .env.example .env
   notepad .env
   ```

   Substitua `cole_sua_chave_aqui` pela chave criada em [Groq Console](https://console.groq.com/keys) e salve.

5. Inicie o pet:

   ```powershell
   .\.venv\Scripts\python.exe desktop.py
   ```

### macOS

1. Instale Python 3.10+ e Git.
2. Abra Terminal, clone o projeto e entre na pasta:

   ```bash
   git clone https://github.com/girardiarthur/NEXUS-AI.git nexus-ai
   cd nexus-ai
   ```

3. Crie e ative um ambiente virtual e instale as dependências:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   python -m pip install -r requirements.txt
   ```

4. Crie `.env` e abra em um editor de texto:

   ```bash
   cp .env.example .env
   open -e .env
   ```

   Substitua `cole_sua_chave_aqui` pela sua chave da Groq e salve.

5. Inicie o pet:

   ```bash
   python desktop.py
   ```

### Linux

1. Instale Python 3.10+, o pacote de `venv` da distribuição e Git.
2. Abra um terminal, clone o projeto e entre na pasta:

   ```bash
   git clone https://github.com/girardiarthur/NEXUS-AI.git nexus-ai
   cd nexus-ai
   ```

3. Crie e ative um ambiente virtual e instale as dependências:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   python -m pip install -r requirements.txt
   ```

   O ambiente virtual evita o erro `externally-managed-environment` do Python do sistema. Se `venv` não estiver disponível no Debian/Ubuntu, instale `python3-venv` pelo gerenciador de pacotes.

4. Crie `.env` e abra em um editor:

   ```bash
   cp .env.example .env
   nano .env
   ```

   Substitua `cole_sua_chave_aqui` pela sua chave da Groq e salve.

5. Inicie o pet:

   ```bash
   python desktop.py
   ```

### Terminal e primeiro início

Para abrir a versão de terminal, com o ambiente virtual ativo, rode `python main.py` (ou `python3 main.py` no macOS/Linux se necessário). Na interface desktop, a chave também pode ser digitada quando solicitada. O app guarda a chave na configuração privada da conta para não pedir em toda inicialização. Se a Groq rejeitar uma chave, a Juma pede outra; o menu do ícone da bandeja também tem **Alterar chave da Groq**.

O `.gitignore` exclui `.env` e `.env.*`, chaves/certificados privados, arquivos comuns de credenciais, bancos `.db` e artefatos de build. `.env.example` é a exceção intencional: contém apenas um marcador, sem segredo. Não remova essas regras ao publicar o projeto.

## Criar um executável

Para gerar um executável no sistema operacional atual:

```bash
python -m pip install -r requirements-build.txt
python build_app.py
```

O arquivo aparece em `dist/`. Para distribuir no Windows, macOS e Linux, gere um pacote em cada sistema; um executável não serve para todos. Cada pessoa ainda precisa da própria chave da Groq.

As respostas podem ser selecionadas com o mouse e copiadas com `Ctrl+C`. Use **Documento** abaixo de uma resposta da Juma para salvá-la em PDF, DOCX ou TXT.

## Documentação detalhada

O [manual em PDF](docs/Documentacao_NEXUS_AI.pdf) explica a arquitetura, os módulos e arquivos, o fluxo de conversa, a persistência, a API, a interface, a geração de documentos e a criação de executáveis.

## Estrutura

```text
.
├── assets/               # Animações da Juma
├── config/settings.py    # Personalidade e nome padrão
├── core/                 # API, conversa e SQLite
├── data/                 # Banco local criado na execução
├── desktop.py            # Aplicação desktop
├── main.py               # Aplicação de terminal
├── requirements.txt      # Dependências de execução
└── requirements-build.txt
```

O modelo `openai/gpt-oss-20b` e a busca integrada são fornecidos pela Groq. O modelo decide quando pesquisar; não é necessária uma chave de busca separada. Perguntas pesquisadas podem levar mais tempo e consumir mais uso da API.
