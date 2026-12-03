# 🎯 Roleta de Sorteio Rápida (R.S.R)

Repositório criado com o intuito de auxiliar profissionais educacionais em momentos de atividades em grupo. Ao utilizar Chromebooks *low specs* sabemos das limitações existentes e, visando tais problemas, vos entrego uma solução simples em duas versões.

A versão online visa o menor consumo possível de memória RAM e carga do processador, e o arquivo executável para Windows segue exatamente a mesma linha de leveza e agilidade.

> **Agradeço por utilizar a nossa roleta.**  
> *Todos os repositórios presentes são fruto da necessidade de arquivos simples para o dia a dia educacional, munido da utilização de inteligência artificial.*

---

## 🚀 Como Utilizar

Escolha a versão mais adequada para o equipamento disponível em sala de aula:

### 🌐 1. Versão Web / Chromebook (Sem Instalação)
Ideal para Chromebooks educacionais e navegadores em geral, rodando diretamente em uma nova guia com baixíssimo consumo de recursos:
* 👉 **[Clique aqui para abrir a Roleta Online](https://profgeografo1.github.io/roleta-sorteio/)** *(atualize o nome do repositório no link se necessário)*

### 💻 2. Versão Desktop para Windows (`.exe`)
Ideal para computadores Windows sem necessidade de instalar Python ou bibliotecas adicionais:
* 👉 **[Baixar Roleta_Sorteio_RSR.exe (Última Versão)](../../releases/latest)**

---

## ✨ Funcionalidades Principais

* **Dois Modos de Sorteio:**
  * **Intervalo Numérico (`1 a N`):** Gera rapidamente números sequenciais (ideal para listas de chamada).
  * **Lista Personalizada:** Permite colar nomes de alunos, equipes ou temas separados por linha ou vírgula.
* **Gestão de Rodadas:** Opção de **remover o item sorteado** da próxima rodada (evitando repetições) ou mantê-lo na roleta, com histórico visual e botão para restaurar todos os itens a qualquer momento.
* **Controle de Tempo:** Ajuste deslizante de duração do giro entre **2s (rápido)** e **15s (longo)**.
* **Tema Escuro (*Dark Mode*):** Interface de alto contraste projetada para conforto visual em projetores e telas de sala de aula.

---

## 🛠️ Arquitetura e Desenvolvimento

O projeto foi estruturado para eliminar dependências pesadas e garantir execução instantânea em hardware modesto:

* **Versão Web (`index.html`):**
  * Desenvolvida em **HTML5 Canvas** puro com contexto otimizado (`alpha: false`) e sem sombras ou animações CSS pesadas de GPU, garantindo fluidez a 60 FPS mesmo em processadores Celeron/ARM de Chromebooks básicos.
  * Estilização utilitária leve e responsiva.
* **Versão Desktop (`roleta_sorteio.py`):**
  * Transposta para **Python 3** utilizando exclusivamente bibliotecas nativas (`tkinter`, `math`, `random`, `hashlib`, `base64`), mantendo a mesma física de desaceleração (`easeOutQuart`) e identidade visual da versão web.
* **Compilação Automatizada (CI/CD):**
  * Configurada via **GitHub Actions** (`.github/workflows/build-exe.yml`) com **PyInstaller**, gerando e publicando o executável `.exe` automaticamente a cada atualização no código Python.
* **Integridade e Autoria:**
  * Ambas as versões contam com verificação interna de integridade para preservação dos créditos e links oficiais do projeto.

### Executando o código-fonte localmente (Opcional)
Caso deseje rodar diretamente via interpretador Python:
```bash
python roleta_sorteio.py
