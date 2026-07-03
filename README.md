# Computer Vision & Speech to Text Analyzer (Streamlit)

Uma aplicação web completa de Visão Computacional e Transcrição de Áudio desenvolvida utilizando **Streamlit**, **OpenCV**, **faster-whisper** e **SQLAlchemy**, projetada com Arquitetura Limpa para execução local robusta e deploy automatizado no **Render** conectado ao banco de dados **Neon.tech (PostgreSQL)**.

---

## 🌟 Funcionalidades

- **Webcam Integrada**: Captura instantânea diretamente do navegador do usuário.
- **Áudio de Observação**: Captura de áudio pelo microfone para anexar observações de voz à fotografia.
- **Processamento de Visão Computacional (Local & Cloud-ready)**:
  - Resolução da imagem.
  - Brilho e Luminosidade média da imagem.
  - Nitidez da imagem (foco/borrado) utilizando variância do operador Laplaciano.
  - Paleta de Cores predominantes (Top 3 cores via K-Means).
  - Contagem de rostos e estimativa de pessoas usando Haar Cascades do OpenCV.
  - Estrutura pronta para plugar APIs do OpenAI Vision ou Google Gemini.
- **Transcrição de Voz Inteligente**:
  - Transcrição local usando `faster-whisper` (modelo `tiny` otimizado em CPU `int8`).
  - Mecanismo de contingência automática para ambientes com memória limitada (como Render Free Tier).
- **Banco de Dados (Neon.tech / SQLite)**:
  - Persistência estruturada em PostgreSQL.
  - Fallback automático para SQLite local (`local_analises.db`) quando não configurado.
  - Inicialização automática de tabelas.
- **Histórico & Dashboard**:
  - Filtros de busca por palavra-chave e períodos de data.
  - Visualizador detalhado com botões para baixar ou excluir fotografias/transcrições.
  - Gráficos e indicadores interativos construídos via Plotly.
  - Exportação de dados consolidados em formatos CSV e JSON.

---

## 🏗️ Arquitetura do Projeto

O projeto segue os princípios da **Clean Architecture** e separação de camadas (**SOLID**):

```text
computer-vision-streamlit/
├── app.py                     # Ponto de entrada da aplicação Streamlit e Router
├── requirements.txt           # Dependências de bibliotecas Python
├── render.yaml                # Arquivo de infraestrutura como código para o Render
├── runtime.txt                # Especificação do interpretador Python (3.12.3)
├── .env.example               # Exemplo de configuração das variáveis de ambiente
├── .env                       # Configurações ativas de ambiente (ignorado no git)
├── alembic.ini                # Arquivo de configuração de migrações do Alembic
├── assets/
│   └── css/
│       └── style.css          # Design System e estilo visual premium (CSS customizado)
├── config/
│   └── settings.py            # Variáveis do sistema e utilidades de caminho do OS
├── database/
│   ├── connection.py          # Gerenciador de conexão com o banco e inicialização
│   └── migrations/            # Scripts e controle de versões do Alembic
├── models/
│   └── analise.py             # Modelo SQLAlchemy representando a tabela "analises"
├── repositories/
│   └── analise_repository.py  # Operações diretas de banco (Padrão Repository)
├── services/
│   ├── image_analysis.py      # Lógica de análise de imagem com OpenCV
│   ├── transcription.py       # Lógica de Speech-to-Text com Whisper
│   └── storage.py             # Gerenciamento de escrita/deleção física de arquivos
├── controllers/
│   └── app_controller.py      # Orquestrador de fluxo entre as Camadas de Visão, Áudio e Banco
├── components/
│   ├── camera.py              # Visual da câmera e gravação
│   ├── history.py             # Visual do histórico de registros e buscas
│   └── dashboard.py           # Painel de métricas analíticas e Plotly
├── utils/
│   └── logger.py              # Serviço de log unificado (Console + Arquivo local)
├── data/
│   └── uploads/               # Pasta de armazenamento local das fotos
└── logs/                      # Pasta de logs de runtime da aplicação
```

---

## 🛠️ Tecnologias Utilizadas

- **Interface**: Streamlit (>=1.39.0 com `st.audio_input` nativo)
- **Visual**: CSS customizado e Plotly
- **Visão Computacional**: OpenCV (Headless) & Pillow & NumPy
- **Transcrição**: faster-whisper (CTranslate2)
- **ORM / Migrations**: SQLAlchemy & Alembic
- **Banco de Dados**: PostgreSQL (Neon.tech) / SQLite
- **Configuração**: python-dotenv
- **Servidor de Produção**: Render

---

## 🚀 Instalação e Execução Local

### 1. Instalar Dependências

No terminal do seu sistema operacional, instale todas as bibliotecas necessárias de forma global:

```bash
pip install -r requirements.txt
```

### 2. Configurar Variáveis de Ambiente

Renomeie ou copie o arquivo `.env.example` para `.env`:

```bash
copy .env.example .env
```

Abra o arquivo `.env` e configure conforme necessário. Se deixar a variável `DATABASE_URL` vazia, o sistema utilizará automaticamente um banco SQLite local (`local_analises.db`).

### 3. Rodar a Aplicação

Inicie o Streamlit no terminal:

```bash
streamlit run app.py
```

---

## 🌐 Configuração do Banco de Dados Neon.tech

1. Acesse o console do [Neon.tech](https://neon.tech/) e crie uma conta gratuita.
2. Crie um novo projeto e selecione a versão do PostgreSQL compatível.
3. Copie a **Connection String** exibida no dashboard (formato: `postgresql://user:password@host/dbname?sslmode=require`).
4. Cole esta URL no seu arquivo `.env` local na variável `DATABASE_URL` ou insira-a nas configurações do Render.
5. As tabelas serão criadas de forma automática na primeira execução da aplicação.

---

## 📦 Migrações com Alembic

Caso precise rodar ou gerar novas migrações estruturadas para o banco de dados:

1. **Gerar Migração Inicial (Autodetecção)**:
   ```bash
   alembic revision --autogenerate -m "criar tabela analises"
   ```
2. **Aplicar Migrações no Banco**:
   ```bash
   alembic upgrade head
   ```

---

## ☁️ Deploy no Render

Esta aplicação está totalmente pronta para Deploy Contínuo no Render sempre que houver novos commits na branch `main` do GitHub.

### Passos para Configuração no Render:

1. Crie uma conta no [Render](https://render.com/).
2. Crie um novo **Web Service** e conecte o repositório do seu GitHub.
3. O Render utilizará as especificações definidas em `render.yaml`:
   - **Runtime**: Python
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `streamlit run app.py --server.port $PORT --server.address 0.0.0.0`
4. Nas configurações do Web Service no painel do Render, vá em **Environment** e adicione as variáveis de ambiente:
   - `DATABASE_URL`: Sua string de conexão do Neon.tech.
   - `UPLOAD_FOLDER`: `data/uploads`
   - `SECRET_KEY`: Uma chave de segurança de sua escolha.

---

## 💡 Boas Práticas Implementadas

- **Tratamento de Exceções**: Logs completos de erros de conexão ou leitura de arquivos, prevenindo travamento da aplicação.
- **Baixo Acoplamento**: A interface gráfica (Streamlit) não conhece detalhes de queries SQL nem de manipulação física de arquivos, comunicando-se exclusivamente com a camada de Controller.
- **Desempenho no Render**: Carregamento tardio (*lazy loading*) do modelo do Whisper, garantindo que o Web Service não sofra de Out-Of-Memory (OOM) no plano gratuito do Render.
- **UI Responsiva**: Uso do Plotly para visualizações dinâmicas e design responsivo baseado em colunas.
