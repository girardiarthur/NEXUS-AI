# NEXUS AI — documentação do projeto

**Manual técnico e guia de instalação**  
Versão do documento: 31 de dezembro de 2026

## 1. Visão geral

NEXUS AI é um assistente pessoal em Python. A Juma pode ser usada pelo terminal (`main.py`) ou como um pet na área de trabalho (`desktop.py`). As respostas vêm da API da Groq, usando `openai/gpt-oss-20b`; o pedido habilita a ferramenta de busca integrada da Groq para perguntas atuais.

O projeto mantém mensagens e memórias em SQLite. A interface desktop permite copiar as respostas e exportar uma resposta individual para PDF, DOCX ou TXT. O repositório contém o código e as artes, mas não contém uma chave da Groq.

## 2. Estrutura de diretórios

```text
.
├── assets/
│   ├── juma.gif             # Pet animado exibido na área de trabalho
│   ├── juma-avatar.gif      # Avatar circular animado do cabeçalho do chat
│   └── juma.png             # Arte estática original, mantida como recurso
├── config/
│   └── settings.py          # Nome padrão e personalidade
├── core/
│   ├── ai.py                # Configuração da chave e chamadas à Groq
│   ├── assistant.py         # Fluxo e comandos do modo terminal
│   ├── mascote.py           # Desenho ASCII para o terminal
│   ├── memory.py            # Banco SQLite, mensagens e memórias
│   └── personality.py       # Prompt de sistema da Juma
├── data/                    # Banco local do modo executado pelo código
├── docs/
│   ├── Documentacao_NEXUS_AI.md
│   └── Documentacao_NEXUS_AI.pdf
├── .env.example             # Exemplo sem credenciais reais
├── .gitignore               # Regras para arquivos privados/gerados
├── build_app.py             # Empacotador PyInstaller
├── desktop.py               # Aplicativo gráfico
├── main.py                  # Ponto de entrada do terminal
├── requirements.txt         # Dependências da aplicação
└── requirements-build.txt   # Dependências de empacotamento
```

## 3. Responsabilidade de cada arquivo Python

### `main.py`

É a entrada do modo terminal. Mostra o mascote ASCII, cria as tabelas do banco, pergunta o nome do assistente e cria `Assistant`. Se o nome ficar vazio, usa `NOME_PADRAO`.

### `desktop.py`

É a entrada da interface gráfica PySide6.

- **`RespostaWorker`**: executa a chamada à API em uma `QThread`; envia o resultado ou erro à interface por sinais, para a janela continuar responsiva.
- **`MascoteClicavel`**: recebe eventos do mouse no GIF. Um clique abre o chat; arrastar move o pet. O ponto de referência guardado fica na base do mascote, preservando sua posição ao voltar do chat.
- **`JanelaConversa`**: monta o cabeçalho, histórico, campo de mensagem e botões. `adicionar_balao` cria mensagens selecionáveis; respostas da Juma recebem **Copiar** e **Documento**. `salvar_documento` oferece PDF, DOCX e TXT. `enviar` inclui prompt, histórico e memórias no pedido. `finalizar` grava a conversa e atualiza a tela. `mostrar_erro` mostra falhas e solicita outra chave quando a Groq devolve 401.
- **`Mascote`**: mantém a página transparente do pet e a página do chat numa mesma janela. Expande para o chat, volta ao GIF e posiciona a janela a partir do ponto de referência do pet.
- **`criar_icone`**: desenha o ícone simples da bandeja do sistema.
- **`solicitar_chave_api`**: abre uma caixa protegida para digitar ou trocar a chave e grava a configuração da conta.
- **`main`**: inicia `QApplication`, solicita chave/nome se necessário, inicializa SQLite e a bandeja, configura as ações do menu e abre o pet.

### `core/ai.py`

Define `caminho_configuracao`, que escolhe um arquivo de configuração por sistema operacional, e `salvar_chave_api`, que grava a chave nesse arquivo. Em sistemas POSIX, aplica permissão de leitura/escrita apenas para o usuário (`0600`). Carrega a configuração da conta e usa `.env` do repositório como fallback.

`gerar_resposta(prompt, historico, mensagem)` cria um cliente Groq, monta as mensagens `system`, histórico e pergunta atual, habilita `browser_search` e devolve texto e contagem de tokens. Se não encontrar uma chave, levanta um erro claro. O modo terminal imprime a contagem; a interface desktop usa o texto.

### `core/assistant.py`

Implementa o modo terminal. `Assistant.__init__` prepara o prompt, carrega as dez mensagens mais recentes e as memórias. `iniciar` mantém o ciclo de entrada e reconhece `ajuda`, `limpar` e `sair`. `responder` envia a pergunta, grava usuário e resposta, atualiza o histórico e imprime o consumo de tokens.

### `core/memory.py`

Cria e acessa o SQLite. O modo fonte usa `data/nexus.db`. No executável empacotado, o banco vai para a pasta de dados do usuário: `%LOCALAPPDATA%\NEXUS AI` no Windows, `~/Library/Application Support/NEXUS AI` no macOS ou `$XDG_DATA_HOME/nexus-ai` no Linux (por padrão `~/.local/share/nexus-ai`).

`inicializar_banco` cria:

- `mensagens`: identificador, papel (`user`/`assistant`), conteúdo e horário.
- `memorias`: identificador, categoria, informação e horário.

`salvar_mensagem` e `salvar_memoria` inserem registros com parâmetros SQLite. `carregar_historico` e `carregar_memorias` leem os registros em ordem de inserção. A aplicação reduz o histórico carregado às dez mensagens mais recentes antes de enviá-lo ao modelo.

### `core/personality.py`

`criar_prompt(nome)` combina o nome selecionado com valores de `PERSONALIDADE`. Define a personagem como mascote virtual, seu tom e objetivo, além de regras para não inventar fatos e pesquisar quando a pergunta depender de dados atuais.

### `core/mascote.py`

`mostrar_mascote` imprime o desenho ASCII da gatinha no terminal. O GIF da interface desktop é carregado separadamente por `desktop.py`.

### `config/settings.py`

Define `NOME_PADRAO` e o dicionário `PERSONALIDADE` com estilo, tom, formalidade, curiosidade, perfil, objetivo e atributos da personagem. É o lugar para ajustar o comportamento inicial da Juma sem mudar o fluxo da aplicação.

### `build_app.py`

Chama PyInstaller com modo `onefile` e `windowed`, nomeia o executável e inclui a pasta `assets`. Usa `os.pathsep` para formar o argumento de dados correto em Windows (`;`) e Unix (`:`). O resultado fica em `dist/`.

## 4. Fluxo de uma conversa desktop

1. `desktop.py` inicia Qt e lê uma chave disponível; sem chave, mostra a caixa de entrada.
2. A pessoa escolhe o nome da Juma e o app abre o mascote perto do canto inferior direito.
3. Clicar no pet abre o chat. Arrastá-lo atualiza seu ponto de referência.
4. Ao enviar uma pergunta, a interface desabilita temporariamente o campo e inicia `RespostaWorker`.
5. O worker combina o prompt, até dez mensagens anteriores e memórias do SQLite. A chamada à Groq pode usar busca web.
6. A resposta volta por sinal, é exibida e gravada com a pergunta. O campo é reativado.
7. **Copiar** envia a resposta para a área de transferência. **Documento** abre um seletor e salva a resposta atual no formato escolhido.
8. A seta retorna ao pet na posição anterior. O botão de minimizar oculta o chat para a bandeja.

## 5. Chave da API e arquivos privados

O `.env.example` contém só um marcador. Cada usuário cria seu próprio `.env` a partir dele e coloca uma chave obtida na Groq. O `.env` do projeto está no `.gitignore`.

Quando a chave é digitada pela interface, `salvar_chave_api` grava a configuração em:

| Sistema | Caminho |
| --- | --- |
| Windows | `%APPDATA%\NEXUS AI\.env` |
| macOS | `~/Library/Application Support/NEXUS AI/.env` |
| Linux | `${XDG_CONFIG_HOME:-~/.config}/nexus-ai/.env` |

Uma variável `GROQ_API_KEY` já definida no ambiente tem precedência. Em seguida, é carregada a configuração privada da conta; `.env` do projeto é o fallback. A chave nunca deve ser colocada no código, no README, em imagens de tela ou em commits.

O `.gitignore` exclui `.env`, `.env.*` (mantém `.env.example`), chaves privadas e formatos de certificado, JSON de credenciais, bancos `.db`, ambiente virtual e artefatos de build. O histórico e as memórias são dados locais; não devem ser enviados ao GitHub.

## 6. Dependências

`requirements.txt` lista:

- `groq`: cliente da API Groq.
- `python-dotenv`: leitura de arquivos `.env`.
- `PySide6`: janelas, eventos, animação GIF, bandeja e diálogo de arquivos.
- `python-docx`: escrita de documentos Word DOCX.
- `reportlab`: geração de PDF.

`requirements-build.txt` inclui essas dependências e `pyinstaller`, necessário apenas para criar executáveis.

## 7. Instalação e execução

O README principal contém instruções copiáveis para Windows, macOS e Linux: clonar o repositório, criar `.venv`, instalar `requirements.txt`, criar `.env` e rodar `desktop.py`. Para o terminal, rode `main.py`. O Linux deve usar `.venv` para evitar instalar pacotes no Python gerenciado do sistema.

Para empacotar, instale `requirements-build.txt` e rode `python build_app.py`. Compile em cada sistema-alvo; um executável Linux não é executável Windows/macOS. A aplicação continua precisando de internet para acessar a Groq e de uma chave própria por usuário.

## 8. Limites e comportamento conhecido

- O limite de tokens é definido pela conta e pelo modelo na Groq. Um erro HTTP 429 indica limite de uso, não uma chave incorreta; siga o prazo de espera informado na mensagem da API.
- Uma resposta 401 significa que a chave foi rejeitada. A interface permite digitá-la novamente e mantém a pergunta no campo para uma nova tentativa.
- A busca web é uma ferramenta da API Groq; o app não faz uma busca local.
- A exportação cria um arquivo por resposta da Juma. Ela não exporta a conversa inteira como um único documento.
- O banco SQLite no modo fonte fica dentro de `data/`; no executável, fica na pasta de dados da plataforma.
