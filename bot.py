import discord
from discord.ext import commands
from discord import app_commands
import json
import os
from datetime import datetime
from typing import Literal, Optional

# Importa as configurações
import config

# --- CONFIGURAÇÕES INICIAIS ---
ARQUIVO_DADOS = "dados.json"

# Categorias de mídia
TIPOS_MIDIA = ["filme", "série", "anime", "livro"]
STATUS = ["quero_ver", "assistindo", "concluído", "em_espera"]

# --- GERENCIAMENTO DE DADOS (JSON) ---
def carregar_dados():
    """Carrega os dados do arquivo JSON."""
    if os.path.exists(ARQUIVO_DADOS):
        with open(ARQUIVO_DADOS, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {"usuarios": {}, "config": {"categoria_padrao": "assistir"}}

def salvar_dados(dados):
    """Salva os dados no arquivo JSON."""
    with open(ARQUIVO_DADOS, 'w', encoding='utf-8') as f:
        json.dump(dados, f, indent=4, ensure_ascii=False)

def obter_usuario(dados, user_id: str, criar_se_nao_existir=True):
    """Obtém ou cria um usuário."""
    if user_id not in dados["usuarios"] and criar_se_nao_existir:
        dados["usuarios"][user_id] = {
            "lista": [],
            "nuvem_sync": {}
        }
    return dados["usuarios"].get(user_id)

# Inicializa o cliente do Discord com as intents necessárias
intents = discord.Intents.default()
intents.message_content = True
intents.members = True

client = discord.Client(intents=intents)
tree = app_commands.CommandTree(client)

# --- EVENTOS DO BOT ---
@client.event
async def on_ready():
    """Função executada quando o bot fica online."""
    print(f'Bot logado como {client.user}!')
    print('Sincronizando comandos de barra...')
    await tree.sync()
    print('Comandos sincronizados!')

# --- COMANDOS DE BARRA ---
@tree.command(name="adicionar", description="Adiciona um item à sua lista")
async def adicionar(
    interaction: discord.Interaction,
    tipo: Literal["filme", "série", "anime", "livro"],
    nome: str,
    status: Literal["quero_ver", "assistindo", "concluído", "em_espera"],
    nota: Optional[int] = None,
    descricao: Optional[str] = None
):
    """Adiciona um novo item à lista do usuário."""
    dados = carregar_dados()
    user_id = str(interaction.user.id)
    
    # Obtém ou cria o usuário
    usuario = obter_usuario(dados, user_id)
    
    # Cria o novo item
    novo_item = {
        "id": len(usuario["lista"]) + 1,
        "tipo": tipo,
        "nome": nome,
        "status": status,
        "nota": nota,
        "descricao": descricao,
        "adicionado_nuvem": False,
        "data_adicionado": datetime.now().isoformat()
    }
    
    # Adiciona à lista do usuário
    usuario["lista"].append(novo_item)
    salvar_dados(dados)
    
    await interaction.response.send_message(
        f"✅ **{nome}** adicionado à sua lista como **{status.replace('_', ' ')}**!",
        ephemeral=True
    )

@tree.command(name="minha_lista", description="Mostra sua lista de itens ou de outro usuário")
@app_commands.describe(usuario="Usuário para ver a lista (opcional)")
async def minha_lista(interaction: discord.Interaction, usuario: discord.Member = None):
    """Mostra a lista de itens do usuário ou de outro usuário mencionado."""
    dados = carregar_dados()
    
    # Se um usuário for mencionado, mostra a lista dele, senão mostra a do autor
    if usuario:
        user_id = str(usuario.id)
        nome_usuario = usuario.display_name
    else:
        user_id = str(interaction.user.id)
        nome_usuario = interaction.user.name
    
    usuario = obter_usuario(dados, user_id, criar_se_nao_existir=False)
    
    if not usuario or not usuario["lista"]:
        if usuario:
            await interaction.response.send_message(f"{nome_usuario} ainda não tem itens na lista.", ephemeral=True)
        else:
            await interaction.response.send_message("Sua lista está vazia! Use `/adicionar` para adicionar itens.", ephemeral=True)
        return
    
    # Agrupa itens por status
    itens_por_status = {status: [] for status in STATUS}
    for item in usuario["lista"]:
        itens_por_status[item["status"]].append(item)
    
    # Cria a mensagem formatada
    mensagem = f"## 📋 Lista de {nome_usuario}\n\n"
    
    for status, itens in itens_por_status.items():
        if not itens:
            continue
            
        mensagem += f"### {status.replace('_', ' ').title()}\n"
        
        for item in itens:
            linha = f"{item['id']}. **{item['nome']}**"
            if item['nota'] is not None:
                linha += f" ⭐ {item['nota']}/10"
            if item['descricao']:
                linha += f" - {item['descricao']}"
            mensagem += f"{linha}\n"
        
        mensagem += "\n"
    
    await interaction.response.send_message(mensagem, ephemeral=True)

@tree.command(name="editar", description="Edita um item da sua lista")
async def editar(
    interaction: discord.Interaction,
    id_item: int,
    status: Optional[Literal["quero_ver", "assistindo", "concluído", "em_espera"]] = None,
    nota: Optional[int] = None,
    descricao: Optional[str] = None
):
    """Edita um item existente na lista do usuário."""
    dados = carregar_dados()
    user_id = str(interaction.user.id)
    usuario = obter_usuario(dados, user_id, criar_se_nao_existir=False)
    
    if not usuario or not usuario["lista"]:
        await interaction.response.send_message("Você não tem nenhum item na lista para editar.", ephemeral=True)
        return
    
    # Encontra o item pelo ID
    item = next((item for item in usuario["lista"] if item["id"] == id_item), None)
    
    if not item:
        await interaction.response.send_message("Item não encontrado na sua lista.", ephemeral=True)
        return
    
    # Atualiza os campos fornecidos
    if status:
        item["status"] = status
    if nota is not None:
        item["nota"] = nota
    if descricao is not None:
        item["descricao"] = descricao
    
    salvar_dados(dados)
    
    await interaction.response.send_message(
        f"✅ Item **{item['nome']}** atualizado com sucesso!",
        ephemeral=True
    )

@tree.command(name="marcar_nuvem", description="Marca um item como adicionado à Nuvem")
async def marcar_nuvem(interaction: discord.Interaction, id_item: int):
    """Marca um item como sincronizado com a Nuvem."""
    dados = carregar_dados()
    user_id = str(interaction.user.id)
    usuario = obter_usuario(dados, user_id, criar_se_nao_existir=False)
    
    if not usuario or not usuario["lista"]:
        await interaction.response.send_message("Você não tem nenhum item na lista.", ephemeral=True)
        return
    
    # Encontra o item pelo ID
    item = next((item for item in usuario["lista"] if item["id"] == id_item), None)
    
    if not item:
        await interaction.response.send_message("Item não encontrado na sua lista.", ephemeral=True)
        return
    
    # Atualiza o status de sincronização
    item["adicionado_obsidian"] = True
    
    # Adiciona ao registro de sincronização
    if "nuvem_sync" not in usuario:
        usuario["nuvem_sync"] = {}
    
    usuario["nuvem_sync"][str(id_item)] = datetime.now().isoformat()
    
    salvar_dados(dados)
    
    await interaction.response.send_message(
        f"✅ **{item['nome']}** marcado como adicionado à Nuvem!",
        ephemeral=True
    )

@tree.command(name="itens_sem_nuvem", description="Mostra itens não sincronizados com a Nuvem")
async def itens_sem_nuvem(interaction: discord.Interaction):
    """Mostra itens que ainda não foram sincronizados com a Nuvem."""
    dados = carregar_dados()
    user_id = str(interaction.user.id)
    usuario = obter_usuario(dados, user_id, criar_se_nao_existir=False)
    
    if not usuario or not usuario["lista"]:
        await interaction.response.send_message("Sua lista está vazia!", ephemeral=True)
        return
    
    # Filtra itens não sincronizados
    itens_nao_sincronizados = [
        item for item in usuario["lista"] 
        if not item.get("adicionado_nuvem", False)
    ]
    
    if not itens_nao_sincronizados:
        await interaction.response.send_message("Todos os itens já foram sincronizados com a Nuvem!", ephemeral=True)
        return
    
    # Formata a mensagem
    mensagem = "## 📋 Itens não sincronizados com a Nuvem\n\n"
    
    for item in itens_nao_sincronizados:
        linha = f"- **{item['nome']}** ({item['tipo'].title()})"
        if item.get('status'):
            linha += f" - {item['status'].replace('_', ' ').title()}"
        mensagem += f"{linha}\n"
    
    mensagem += "\nUse `/marcar_nuvem ID` para marcar como sincronizado."
    
    await interaction.response.send_message(mensagem, ephemeral=True)


# --- COMANDOS DE PERFIL ---

@tree.command(name="perfil", description="Mostra seu perfil com estatísticas ou de outro usuário")
@app_commands.describe(usuario="Usuário para ver o perfil (opcional)")
async def perfil(interaction: discord.Interaction, usuario: discord.Member = None):
    """Mostra o perfil do usuário ou de outro usuário mencionado."""
    dados = carregar_dados()
    
    # Se um usuário for mencionado, mostra o perfil dele, senão mostra o do autor
    if usuario:
        user_id = str(usuario.id)
        nome_usuario = usuario.display_name
    else:
        user_id = str(interaction.user.id)
        nome_usuario = interaction.user.name
    
    usuario = obter_usuario(dados, user_id, criar_se_nao_existir=False)
    
    if not usuario or not usuario.get("lista"):
        if usuario:
            await interaction.response.send_message(f"{nome_usuario} ainda não tem itens na lista.", ephemeral=True)
        else:
            await interaction.response.send_message("Você ainda não tem itens na sua lista. Use `/adicionar` para começar!", ephemeral=True)
        return
    
    # Conta itens por tipo e status
    contagem = {
        "total": len(usuario["lista"]),
        "por_tipo": {tipo: 0 for tipo in TIPOS_MIDIA},
        "por_status": {status: 0 for status in STATUS},
        "sincronizados": sum(1 for item in usuario["lista"] if item.get("adicionado_nuvem", False)),
        "com_nota": sum(1 for item in usuario["lista"] if item.get("nota") is not None)
    }
    
    for item in usuario["lista"]:
        contagem["por_tipo"][item["tipo"]] += 1
        contagem["por_status"][item["status"]] += 1
    
    # Cria a mensagem formatada
    mensagem = f"# 📊 Perfil de {nome_usuario}\n\n"
    
    # Estatísticas gerais
    mensagem += "## 📈 Estatísticas Gerais\n"
    mensagem += f"- 🎬 **Total de itens:** {contagem['total']}\n"
    mensagem += f"- ☁️ **Sincronizados com a Nuvem:** {contagem['sincronizados']}/{contagem['total']}\n"
    mensagem += f"- ⭐ **Itens avaliados:** {contagem['com_nota']}/{contagem['total']}\n\n"
    
    # Por tipo
    mensagem += "## 🏷️ Por Tipo\n"
    for tipo, quantidade in contagem["por_tipo"].items():
        if quantidade > 0:
            mensagem += f"- {tipo.title()}: {quantidade}\n"
    mensagem += "\n"
    
    # Por status
    mensagem += "## 📌 Por Status\n"
    for status, quantidade in contagem["por_status"].items():
        if quantidade > 0:
            mensagem += f"- {status.replace('_', ' ').title()}: {quantidade}\n"
    
    await interaction.response.send_message(mensagem, ephemeral=True)

@tree.command(name="remover", description="Remove um item da sua lista")
async def remover(interaction: discord.Interaction, id_item: int):
    """Remove um item da lista do usuário."""
    dados = carregar_dados()
    user_id = str(interaction.user.id)
    usuario = obter_usuario(dados, user_id, criar_se_nao_existir=False)
    
    if not usuario or not usuario["lista"]:
        await interaction.response.send_message("Você não tem itens na lista para remover.", ephemeral=True)
        return
    
    # Encontra o índice do item
    item_index = next((i for i, item in enumerate(usuario["lista"]) if item["id"] == id_item), None)
    
    if item_index is None:
        await interaction.response.send_message("Item não encontrado na sua lista.", ephemeral=True)
        return
    
    # Remove o item
    item_removido = usuario["lista"].pop(item_index)
    
    # Atualiza os IDs dos itens restantes
    for i in range(item_index, len(usuario["lista"])):
        usuario["lista"][i]["id"] -= 1
    
    # Remove do registro de sincronização se existir
    if "nuvem_sync" in usuario and str(id_item) in usuario["nuvem_sync"]:
        del usuario["nuvem_sync"][str(id_item)]
    
    salvar_dados(dados)
    
    await interaction.response.send_message(
        f"✅ **{item_removido['nome']}** foi removido da sua lista.",
        ephemeral=True
    )

@tree.command(name="start", description="Inicia sua lista de mídias")
async def start(interaction: discord.Interaction):
    """Inicia a lista de mídias do usuário."""
    dados = carregar_dados()
    user_id = str(interaction.user.id)
    
    if user_id not in dados["usuarios"]:
        obter_usuario(dados, user_id)
        salvar_dados(dados)
        mensagem = "✅ Sua lista de mídias foi criada com sucesso!\n\n"
        mensagem += "**Comandos disponíveis:**\n"
        mensagem += "- `/adicionar` - Adiciona um novo item à sua lista\n"
        mensagem += "- `/minha_lista` - Mostra todos os itens da sua lista\n"
        mensagem += "- `/editar` - Edita um item existente\n"
        mensagem += "- `/remover` - Remove um item da lista\n"
        mensagem += "- `/perfil` - Mostra suas estatísticas\n"
        mensagem += "- `/marcar_nuvem` - Marca um item como sincronizado com a Nuvem\n"
        mensagem += "- `/itens_sem_nuvem` - Mostra itens não sincronizados"
    else:
        mensagem = "✅ Você já tem uma lista de mídias. Use `/minha_lista` para ver seus itens."
    
    await interaction.response.send_message(mensagem, ephemeral=True)
# --- COMANDOS DO BOT ---

# --- INICIA O BOT ---
# Coloque o token do seu bot aqui. MANTENHA SEU TOKEN EM SEGREDO!
client.run(config.TOKEN)