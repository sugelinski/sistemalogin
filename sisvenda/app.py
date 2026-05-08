import sqlite3
import datetime
import getpass

# ====================== CONEXÃO COM O BANCO ======================
def conectar_db():
    conn = sqlite3.connect('loja.db')
    conn.row_factory = sqlite3.Row  # Para acessar colunas por nome
    return conn

# ====================== CRIAÇÃO DAS TABELAS ======================
def criar_tabelas():
    conn = conectar_db()
    cursor = conn.cursor()
    
    # Tabela de Usuários (Login)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    ''')
    
    # Tabela de Clientes
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS clientes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            email TEXT,
            telefone TEXT,
            cpf TEXT UNIQUE,
            data_cadastro TEXT
        )
    ''')
    
    # Tabela de Produtos
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS produtos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            preco REAL NOT NULL,
            estoque INTEGER NOT NULL DEFAULT 0
        )
    ''')
    
    # Tabela de Vendas
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS vendas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cliente_id INTEGER,
            data_venda TEXT,
            total REAL,
            FOREIGN KEY (cliente_id) REFERENCES clientes(id)
        )
    ''')
    
    # Tabela de Itens da Venda
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS venda_itens (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            venda_id INTEGER,
            produto_id INTEGER,
            quantidade INTEGER,
            preco_unitario REAL,
            FOREIGN KEY (venda_id) REFERENCES vendas(id),
            FOREIGN KEY (produto_id) REFERENCES produtos(id)
        )
    ''')
    
    conn.commit()
    conn.close()

# ====================== USUÁRIO PADRÃO ======================
def criar_usuario_padrao():
    conn = conectar_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM usuarios WHERE username = 'admin'")
    if not cursor.fetchone():
        cursor.execute("INSERT INTO usuarios (username, password) VALUES (?, ?)", ('admin', 'admin123'))
        conn.commit()
    conn.close()

# ====================== LOGIN ======================
def login():
    print("\n" + "="*40)
    print("          SISTEMA DE LOGIN")
    print("="*40)
    
    tentativas = 3
    while tentativas > 0:
        username = input("Usuário: ").strip()
        password = getpass.getpass("Senha: ")
        
        conn = conectar_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM usuarios WHERE username = ? AND password = ?", (username, password))
        usuario = cursor.fetchone()
        conn.close()
        
        if usuario:
            print(f"\n✅ Login realizado com sucesso! Bem-vindo, {username}!")
            return True
        else:
            tentativas -= 1
            print(f"❌ Usuário ou senha inválidos. Tentativas restantes: {tentativas}")
    
    print("Você excedeu o número de tentativas.")
    return False

# ====================== CADASTRO DE CLIENTE ======================
def cadastrar_cliente():
    print("\n" + "="*40)
    print("       CADASTRO DE CLIENTE")
    print("="*40)
    
    nome = input("Nome completo: ").strip()
    email = input("Email: ").strip()
    telefone = input("Telefone: ").strip()
    cpf = input("CPF (opcional): ").strip()
    
    data_atual = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    conn = conectar_db()
    cursor = conn.cursor()
    try:
        cursor.execute('''
            INSERT INTO clientes (nome, email, telefone, cpf, data_cadastro)
            VALUES (?, ?, ?, ?, ?)
        ''', (nome, email, telefone, cpf or None, data_atual))
        conn.commit()
        print("✅ Cliente cadastrado com sucesso!")
    except sqlite3.IntegrityError:
        print("❌ Erro: CPF já cadastrado!")
    finally:
        conn.close()

# ====================== CADASTRO DE PRODUTO ======================
def cadastrar_produto():
    print("\n" + "="*40)
    print("       CADASTRO DE PRODUTO")
    print("="*40)
    
    nome = input("Nome do produto: ").strip()
    try:
        preco = float(input("Preço (R$): ").replace(',', '.'))
        estoque = int(input("Estoque inicial: "))
    except ValueError:
        print("❌ Valores inválidos!")
        return
    
    conn = conectar_db()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO produtos (nome, preco, estoque)
        VALUES (?, ?, ?)
    ''', (nome, preco, estoque))
    conn.commit()
    conn.close()
    print("✅ Produto cadastrado com sucesso!")

# ====================== REALIZAR VENDA ======================
def realizar_venda():
    print("\n" + "="*40)
    print("             REALIZAR VENDA")
    print("="*40)
    
    # Listar clientes
    conn = conectar_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id, nome FROM clientes")
    clientes = cursor.fetchall()
    
    if not clientes:
        print("❌ Nenhum cliente cadastrado. Cadastre um cliente primeiro.")
        conn.close()
        return
    
    print("\nClientes disponíveis:")
    for c in clientes:
        print(f"{c['id']} - {c['nome']}")
    
    try:
        cliente_id = int(input("\nID do cliente: "))
    except ValueError:
        print("❌ ID inválido!")
        conn.close()
        return
    
    # Verificar se cliente existe
    cursor.execute("SELECT id FROM clientes WHERE id = ?", (cliente_id,))
    if not cursor.fetchone():
        print("❌ Cliente não encontrado!")
        conn.close()
        return
    
    itens = []
    total_venda = 0.0
    
    while True:
        # Listar produtos
        cursor.execute("SELECT id, nome, preco, estoque FROM produtos WHERE estoque > 0")
        produtos = cursor.fetchall()
        
        if not produtos:
            print("❌ Nenhum produto com estoque disponível.")
            break
        
        print("\nProdutos disponíveis:")
        for p in produtos:
            print(f"{p['id']} - {p['nome']} | R$ {p['preco']:.2f} | Estoque: {p['estoque']}")
        
        try:
            prod_id = int(input("\nID do produto (0 para finalizar): "))
            if prod_id == 0:
                break
            quantidade = int(input("Quantidade: "))
        except ValueError:
            print("❌ Entrada inválida!")
            continue
        
        cursor.execute("SELECT nome, preco, estoque FROM produtos WHERE id = ?", (prod_id,))
        produto = cursor.fetchone()
        
        if not produto:
            print("❌ Produto não encontrado!")
            continue
        if quantidade > produto['estoque']:
            print(f"❌ Estoque insuficiente! Disponível: {produto['estoque']}")
            continue
        
        subtotal = produto['preco'] * quantidade
        itens.append({
            'produto_id': prod_id,
            'quantidade': quantidade,
            'preco_unitario': produto['preco']
        })
        total_venda += subtotal
        
        # Atualizar estoque temporariamente (só confirma no final)
        print(f"Adicionado: {quantidade}x {produto['nome']} = R$ {subtotal:.2f}")
    
    if not itens:
        print("Venda cancelada. Nenhum item adicionado.")
        conn.close()
        return
    
    # Registrar venda
    data_atual = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute('''
        INSERT INTO vendas (cliente_id, data_venda, total)
        VALUES (?, ?, ?)
    ''', (cliente_id, data_atual, total_venda))
    venda_id = cursor.lastrowid
    
    # Registrar itens
    for item in itens:
        cursor.execute('''
            INSERT INTO venda_itens (venda_id, produto_id, quantidade, preco_unitario)
            VALUES (?, ?, ?, ?)
        ''', (venda_id, item['produto_id'], item['quantidade'], item['preco_unitario']))
        
        # Atualizar estoque
        cursor.execute("UPDATE produtos SET estoque = estoque - ? WHERE id = ?",
                      (item['quantidade'], item['produto_id']))
    
    conn.commit()
    conn.close()
    
    print("\n" + "="*40)
    print("✅ VENDA REALIZADA COM SUCESSO!")
    print(f"Total da venda: R$ {total_venda:.2f}")
    print("="*40)

# ====================== MENU PRINCIPAL ======================
def menu_principal():
    while True:
        print("\n" + "="*50)
        print("              MENU PRINCIPAL")
        print("="*50)
        print("1. Cadastrar Cliente")
        print("2. Cadastrar Produto")
        print("3. Realizar Venda")
        print("4. Sair")
        print("="*50)
        
        opcao = input("Escolha uma opção: ").strip()
        
        if opcao == "1":
            cadastrar_cliente()
        elif opcao == "2":
            cadastrar_produto()
        elif opcao == "3":
            realizar_venda()
        elif opcao == "4":
            print("Saindo do sistema...")
            break
        else:
            print("Opção inválida!")

# ====================== PROGRAMA PRINCIPAL ======================
if __name__ == "__main__":
    criar_tabelas()
    criar_usuario_padrao()
    
    print("🚀 Sistema de Loja com Login iniciado!")
    
    if login():
        menu_principal()
        