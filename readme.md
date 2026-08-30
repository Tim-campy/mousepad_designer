# 📘 Mousepad Cheatsheet Designer

**Ferramenta desktop para criar cheatsheets personalizadas para mousepads de 800×300 mm.**

Desenvolvida com Python, Tkinter (interface), Cairo (renderização) e Pillow (manipulação de imagens). Permite projetar painéis informativos com texto formatado, tabelas, subpainéis e guias visuais, exportando para PDF e PNG em alta resolução.

## ✨ Funcionalidades

* Canvas interativo com zoom, scroll, grade e guias magnéticas.

* Painéis flexíveis com:

    * Título em aba estilizada (chanfro diagonal).

    * Texto multilinha com formatação rica (negrito, itálico, tamanho variável).

    * Tabelas com até 6 colunas e alinhamento por coluna.

    * Subpainéis (mini‑painéis com bordas arredondadas e word wrap).

    * Bordas arredondadas opcionais.

    * Padding horizontal e vertical ajustáveis.

* Editor de conteúdo rico aberto com duplo clique no painel.

* Organização em blocos (texto, tabela, subpainel) com reordenação e divisão em linhas.

* Alinhamento automático (esquerda, centro, direita) e distribuição uniforme.

* Histórico de ações (desfazer/refazer) com atalhos de teclado.

* Salvar/Abrir projetos em formato JSON (extensão .mouse).

* Exportação para PNG (300 DPI) e PDF com fidelidade ao preview.

* Preview em tempo real em janela separada, usando o mesmo motor Cairo do canvas.

* Atalhos de teclado para agilizar o fluxo de trabalho.

## 🖥️ Captura de Tela
![screenshot01](src/assets/screenshots/screenshot_0001.png)

![screenshot02](src/assets/screenshots/screenshot_0002.png)


## 🛠️ Tecnologias Utilizadas
Tecnologia | Uso 
------|------
Python 3.11 | Linguagem principal 
Tkinter	| Interface gráfica e interação
Cairo (pycairo)	| Renderização vetorial (preview, PNG, PDF)
Pillow	| Manipulação de imagens e ícones

## 📦 Instalação

### Pré‑requisitos

* Python 3.8+ (recomendado 3.11)



### Passo-a-passo
1. Clone ou baixe este repositório:

```bash
git clone https://github.com/seu-usuario/mousepad-designer.git
cd mousepad-designer
```

2. Crie um ambiente virtual (opcional):

```bash
python -m venv venv
source venv/bin/activate    # Linux/Mac
venv\Scripts\activate       # Windows
```

3. Instale as dependências:

```bash
pip install -r requirements.txt
```

4. Execute o programa:

```bash
python main.py
```

## 🚀 Como Usar
### 1. Criar um novo painel
* Clique em "Novo Painel" no painel lateral ou pressione `Ctrl+N`.

* O painel aparece no canvas. Você pode arrastá‑lo, redimensioná‑lo pelo canto inferior direito ou movê‑lo com as setas do teclado.

### 2. Editar o conteúdo
* Duplo clique sobre o painel para abrir o Editor de Conteúdo.

* No editor, você pode:

    * Adicionar blocos de texto, tabela e subpainel.

    * Formatar texto com negrito, itálico e tamanhos diferentes.

    * Ajustar o alinhamento (esquerda, centro, direita) por bloco ou por coluna da tabela.

    * Reordenar blocos com as setas ↑↓.

    * Dividir um bloco de texto em múltiplas linhas.

### 3. Propriedades do painel

No topo do editor de conteúdo, você pode alterar:

* Título: exibido como aba estilizada no canto superior esquerdo.

* Fonte e tamanho padrão.

* Alinhamento global.

* Padding horizontal/vertical (em mm).

### 4. Grade e Guias
* Ative/desative a grade no painel lateral.

* Ajuste o espaçamento (em mm).

* Habilite snap para alinhar automaticamente os painéis à grade.

* Crie guias verticais/horizontais clicando em "+ Guia H/V" e informe a posição em mm.

### 5. Salvando e Abrindo Projetos
* Salvar: `Ctrl+S` ou menu `Arquivo > Salvar`.

* Abrir: `Ctrl+O` ou menu `Arquivo > Abrir`.

* O arquivo terá extensão `.mouse` (formato JSON).

### 6. Preview e Exportação
Preview: clique em "Abrir Preview" ou menu `Exibir > Abrir Preview`. Uma janela separada mostra a renderização em tempo real.

Exportar PNG: menu `Arquivo > Exportar PNG...` ou botão no painel lateral. Gera imagem em 300 DPI.

Exportar PDF: menu `Arquivo > Exportar PDF...` ou botão correspondente.

## ⌨️ Atalhos de Teclado
Atalho | Ação 
------ | ---- 
`Ctrl+N` | Novo painel 
`Ctrl+O`	| Abrir projeto
`Ctrl+S`	| Salvar projeto
`Ctrl+Z`	| Desfazer
`Ctrl+Y`	| Refazer
`Ctrl+A`	| Selecionar todos os painéis
`Ctrl+D`	| Duplicar painel selecionado
`Delete` / `Backspace`	| Excluir painel selecionado
`Setas`	| Mover painel selecionado 1 mm
`Shift+Setas`	| Mover painel selecionado 10 mm
`Ctrl+Scroll`	| Zoom no canvas
`Esc`	| Desmarcar todos os painéis
## 📁 Estrutura do Código

```text
mousepad-designer/
├── main.py                      # Ponto de entrada (ativa DPI awareness)
├── requirements.txt             # Dependências
├── assets/
│   └── icons/                   # Ícones PNG usados nos botões
└── src/
    ├── app/
    │   └── designer.py          # Classe principal (orquestrador)
    ├── models/
    │   └── panel.py             # Modelo de dados do painel
    ├── canvas/
    │   ├── canvas_manager.py    # Zoom, scroll, fundo do canvas
    │   ├── grid_guides.py       # Grade, guias e snap
    │   └── panels_ui.py        # Hit-test e seleção no canvas
    ├── ui/
    │   ├── rich_editor.py       # Editor de conteúdo (janela separada)
    │   ├── property_panel.py    # Painel lateral com propriedades/ferramentas
    │   ├── menu_bar.py          # Barra de menus superior
    │   ├── preview_window.py    # Janela de preview em tempo real
    │   ├── icon_loader.py       # Carrega ícones PNG
    │   └── editors/
    │       ├── base_editor.py
    │       ├── text_editor.py
    │       ├── table_editor.py
    │       ├── subpanel_editor.py
    │       └── formatting_toolbar.py
    ├── controllers/
    │   ├── events_handler.py    # Eventos de mouse (cliques, arrastos)
    │   ├── selection_manager.py # Seleção múltipla
    │   ├── alignment_manager.py # Alinhamento e distribuição
    │   ├── history_manager.py   # Undo/Redo
    │   └── shortcuts.py         # Atalhos de teclado
    ├── file_io/
    │   └── file_manager.py      # Salvar/abrir arquivos .mouse
    └── rendering/
        ├── render_engine.py     # Cálculo de layout (mm→pt)
        └── cairo_renderer.py    # Desenho com Cairo (PNG, PDF, preview)
```

## 🧩 Arquitetura
O projeto segue uma arquitetura modular, dividida em camadas:

* **Modelos** (models/): define a estrutura de dados (Panel e seus blocos).

* **Interface** (ui/): componentes visuais (janelas, painéis, editor).

* **Controladores** (controllers/): gerenciam interações (seleção, alinhamento, histórico).

* **Renderização** (rendering/): calcula o layout e desenha com Cairo.

* **Aplicação** (app/): classe CheatsheetDesigner que integra tudo.

A comunicação é feita por composição: a classe principal instancia os gerenciadores e os passa aos componentes que precisam deles, evitando acoplamento direto entre módulos.

## 🐞 Testes

Atualmente não há testes automatizados. Recomenda-se testar manualmente:

* Criação, movimentação e redimensionamento de painéis.

* Edição de todos os tipos de blocos.

* Exportações PNG/PDF.

* Salvamento e carregamento de projetos.

Para rodar um teste rápido de importação:

```bash
python -c "from src.app.designer import CheatsheetDesigner; print('OK')"
```
## 🚧 Roadmap

□ Suporte a imagens (logos) nos painéis.

□ Cores de texto e fundo por caractere no editor rico.

□ Listas com bullets e numeração no editor de texto.

□ Desfazer/refazer local no editor de conteúdo.

□ Temas de interface (claro/escuro).

□ Exportação para SVG.

□ Auto‑salvamento.

## 🤝 Contribuição

Contribuições são bem‑vindas! Siga os passos:

1. Faça um fork do projeto.

2. Crie uma branch para sua feature (git checkout -b feature/nova-funcionalidade).

3. Commit suas mudanças (git commit -m 'Adiciona nova funcionalidade').

4. Push para a branch (git push origin feature/nova-funcionalidade).

5. Abra um Pull Request.

## 📄 Licença

[MIT](https://choosealicense.com/licenses/mit/)

## 📧 Contato

l.abnercosta@gmail.com