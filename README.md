# 📚 MediaList Bot

Um bot para Discord que ajuda você a organizar suas listas de filmes, séries, animes e livros em um só lugar. Gerencie seus favoritos, acompanhe o que está assistindo/lendo e compartilhe suas descobertas com amigos!

> 🔗 [Adicione o bot ao seu servidor](https://discord.com/oauth2/authorize?client_id=1396290538147414046)

## ✨ Recursos

- 📝 Adicione itens à sua lista pessoal
- 🏷️ Organize por tipo (filme, série, anime, livro)
- 📊 Acompanhe seu progresso (quero ver, assistindo, concluído, em espera)
- ⭐ Avalie e adicione notas aos itens
- 🔍 Visualize sua lista de forma organizada
- 🔄 Sincronização com nuvem (opcional)
- 👥 Perfis de usuário com estatísticas

## 🚀 Como Usar

1. **Adicione o bot ao seu servidor**
   - [Link de convite do bot](https://discord.com/oauth2/authorize?client_id=1396290538147414046)

2. **Comandos disponíveis**
   - `/start` - Inicia sua lista de mídias
   - `/adicionar` - Adiciona um novo item à sua lista
   - `/minha_lista` - Mostra todos os itens da sua lista
   - `/editar` - Edita um item existente
   - `/remover` - Remove um item da lista
   - `/perfil` - Mostra suas estatísticas
   - `/marcar_nuvem` - Marca um item como sincronizado
   - `/itens_sem_nuvem` - Mostra itens não sincronizados

## 🛠️ Configuração

1. **Requisitos**
   - Python 3.8 ou superior
   - Conta no Discord
   - Servidor no Discord (para adicionar o bot)

2. **Instalação**
   ```bash
   # Clone o repositório
   git clone https://github.com/seu-usuario/MediaList-Bot.git
   cd MediaList-Bot
   
   # Instale as dependências
   pip install -r requirements.txt
   
   # Configure o bot
   cp config_example.py config.py
   # Edite o config.py com suas credenciais
   ```

3. **Configuração do Bot**
   - Crie um aplicativo em [Discord Developer Portal](https://discord.com/developers/applications)
   - Vá em "Bot" e clique em "Add Bot"
   - Copie o token e cole no `config.py`
   - Habilite as intenções necessárias (Server Members Intent e Message Content Intent)

## 📝 Arquivos Importantes

- `bot.py` - Código principal do bot
- `config_example.py` - Modelo de configuração (copie para `config.py`)
- `dados.json` - Armazena os dados dos usuários (criado automaticamente)
- `requirements.txt` - Dependências do projeto

## 🔒 Segurança

- Nunca compartilhe seu token do bot
- O arquivo `config.py` está no .gitignore por padrão
- Mantenha seus dados seguros fazendo backup do `dados.json`

## 🤝 Contribuição

Contribuições são bem-vindas! Sinta-se à vontade para abrir issues ou enviar pull requests.

## 📄 Licença

Este projeto está licenciado sob a licença MIT - veja o arquivo [LICENSE](LICENSE) para detalhes.

---

Criado com ❤️ por Leonardo
