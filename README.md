# **Cloud Monitor Automator by infr4sec**  
**Monitoramento Automatizado de Instâncias AWS com Alertas no Telegram**

> **Descrição:**  
> Um script em **Python** que monitora **CPU, memória e rede** das suas instâncias **EC2 (AWS)** em tempo real, **envia alertas imediatos no Telegram** quando limites são ultrapassados e **registra tudo em logs locais**.  
> Perfeito para DevOps, SREs e administradores de cloud.

---

## Funcionalidades

| Ícone | Recurso |
|------|--------|
| **Coleta automática** de métricas do **AWS CloudWatch** (CPU, memória, rede) |
| **Alertas instantâneos** via **Telegram (bot)** |
| **Logs completos** em JSON com timestamp |
| **Configuração simples** via `config.yaml` |
| **Execução a cada 5 minutos** (ou intervalo personalizado) |
| **Fácil agendamento** com **Crontab (Linux)** ou **Task Scheduler (Windows)** |
| **Rodar como serviço (systemd)** em produção |

---

## Estrutura do Projeto

```
cloud-monitor-automator/
├── config.yaml          # Suas configurações (instâncias, limites, Telegram)
├── monitor.py           # Script principal (roda em loop)
├── logger.py            # Sistema de logs em JSON
├── requirements.txt     # Dependências Python
├── logs/                # ← Logs gerados aqui (criado automaticamente)
└── README.md            # ← Este arquivo
```

---

## Requisitos

| Requisito | Como obter |
|---------|------------|
| **Python 3.8+** | [python.org](https://www.python.org/downloads/) |
| **Conta AWS** com acesso a CloudWatch | Crie um usuário IAM com `CloudWatchReadOnlyAccess` |
| **Bot no Telegram** | Use o `@BotFather` |
| **Acesso à internet** | Para enviar alertas |

---

## Instalação Rápida (5 minutos)

### 1. Clone ou baixe o projeto

```bash
git clone https://github.com/seu-usuario/cloud-monitor-automator.git
cd cloud-monitor-automator
```

> *Se preferir, copie os arquivos manualmente.*

---

### 2. Instale as dependências

```bash
pip install -r requirements.txt
```

> Dependências: `boto3`, `requests`, `PyYAML`

---

### 3. Configure o AWS

```bash
aws configure
```

Preencha:
- **Access Key ID**
- **Secret Access Key**
- **Região padrão** (ex: `us-east-1`)
- **Formato de saída**: `json`

> **Dica:** Use um usuário IAM com **apenas leitura** do CloudWatch.

---

### 4. Crie um Bot no Telegram

1. Abra o Telegram e fale com: [@BotFather](https://t.me/BotFather)
2. Digite `/newbot`
3. Dê um nome (ex: `CloudAlertBot`)
4. Copie o **TOKEN** (ex: `123456789:ABCdefGhIJK...`)

---

### 5. Adicione o bot a um canal/grupo

1. Crie um **canal público** ou **grupo**
2. Adicione o bot como **administrador**
3. Descubra o **chat_id**:

```bash
curl "https://api.telegram.org/bot<SEU_TOKEN>/getUpdates"
```

> Procure por `"chat":{"id": -1001234567890}` → esse é o `chat_id`

---

### 6. Edite o `config.yaml`

```yaml
aws:
  region: us-east-1
  instances:
    - instance_id: i-1234567890abcdef0
      name: webserver-01
    - instance_id: i-0987654321fedcba0
      name: dbserver-01

metrics:
  cpu:
    threshold: 80
    period: 300
    statistic: Average

telegram:
  bot_token: "123456789:ABCdefGhIJKlmnoPQRstuVWXyz"
  chat_id: "-1001234567890"

schedule:
  interval_minutes: 5
```

> **Dica:** Para testar rápido, mude `threshold: 1` (alerta em 1% de CPU)

---

## Como Usar

### Teste Manual (1 vez)

```bash
python monitor.py
```

> O script verifica **agora** e entra em loop a cada 5 minutos.

> Pressione `Ctrl+C` para parar.

---

### Agendamento Automático

#### Linux (Crontab) – Recomendado

```bash
crontab -e
```

Adicione esta linha:

```cron
*/5 * * * * cd /caminho/para/cloud-monitor-automator && /usr/bin/python3 monitor.py >> logs/cron.log 2>&1
```

> Roda **a cada 5 minutos**

---

#### Windows (Agendador de Tarefas)

1. Abra **Agendador de Tarefas**
2. Criar Tarefa Básica
3. Nome: `Cloud Monitor`
4. Trigger: **Diariamente** → Repetir a cada **5 minutos**
5. Ação: Iniciar um programa
   - Programa: `python.exe`
   - Argumentos: `C:\caminho\cloud-monitor-automator\monitor.py`
   - Iniciar em: `C:\caminho\cloud-monitor-automator`

---

#### Como Serviço (Linux – Produção)

```bash
sudo nano /etc/systemd/system/cloud-monitor.service
```

Cole:

```ini
[Unit]
Description=Cloud Monitor Automator
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/opt/cloud-monitor-automator
ExecStart=/usr/bin/python3 /opt/cloud-monitor-automator/monitor.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Ative:

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now cloud-monitor.service
```

Verifique:

```bash
sudo systemctl status cloud-monitor.service
```

---

## Exemplo de Alerta no Telegram

```
Alerta CloudWatch
Instância: webserver-01 (i-1234567890abcdef0)
CPU: 85.3% (limite: 80%)
Ação recomendada: revisar workload ou escalar instância.
05/11/2025 14:32:10
```

---

## Logs (exemplo)

Arquivo: `logs/2025-11-05.jsonl`

```json
{"timestamp": "2025-11-05T14:32:10.123456", "instance_id": "i-1234567890abcdef0", "instance_name": "webserver-01", "cpu_usage": 85.3, "threshold": 80, "alert_sent": true}
```

> Um log por linha → fácil de processar com `jq`, Python, etc.

---

## Testes Recomendados

| Teste | Como Fazer |
|------|-----------|
| **Alerta de CPU** | Baixe o `threshold` para `1` no `config.yaml` |
| **Sem internet** | Desconecte → erro será logado |
| **Token errado** | Coloque um token falso → erro 401 |
| **Instância inválida** | Use um ID falso → `cpu_usage: null` |

---

## Solução de Problemas

| Problema | Solução |
|--------|--------|
| `No module named 'boto3'` | Rode `pip install -r requirements.txt` |
| `Invalid access key` | Verifique `aws configure` |
| `Bot não envia mensagem` | Teste com `curl` ou verifique o `chat_id` |
| `Nenhum dado do CloudWatch` | Instale o **CloudWatch Agent** na EC2 (para memória/disco) |

---

## Próximos Passos (Futuro)

- [ ] Suporte ao **Azure Monitor**
- [ ] Alertas no **Discord**
- [ ] Dashboard web com **Flask + Chart.js**
- [ ] Auto-remediação com **AWS Lambda + Auto Scaling**

---

## Licença

**MIT License** – Use, modifique e compartilhe livremente.

---

**Pronto! Seu monitor está no ar.**

> **Comando final para iniciar agora:**
```bash
python monitor.py
```

> **Quando quiser o Projeto 2 (Azure + Discord), é só dizer:**  
> **“Vamos para o Projeto 2”**

---

**Desenvolvido com ❤️ por um DevOps que odeia surpresas às 3h da manhã. by infr4Sec**